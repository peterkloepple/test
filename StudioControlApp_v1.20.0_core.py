# -*- coding: utf-8 -*-
# ============================================================================
#  Studio Control App  -  Alles-in-einem Steuerprogramm
# ============================================================================
#  Datei   : StudioControlApp.py
#  Version : 1.20.0
#  Autor   : T. Pfeiffer
#
#  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
#  Nutzung nur mit einer von T. Pfeiffer erteilten Lizenz. Unerlaubte Nutzung
#  ist eine Urheberrechtsverletzung und strafbar (Paragraphen 106, 108a UrhG).
#  Es gilt der Lizenzvertrag (EULA) T. Pfeiffer, Fassung 1.1.0
#  (Lizenzvertrag_T_Pfeiffer.pdf).
#
#  v1.20.0 - PIN gilt jetzt fuer die Seiten Geraete, Handy-App und Info & Update:
#           ohne PIN sind sie nicht sichtbar; zwischen diesen drei Seiten bleibt
#           es offen, beim Wechsel auf jede andere Seite wird wieder gesperrt.
#           iPhone-App (Studio Control iOS) aktualisiert sich ueber das Netzwerk
#           mit diesem Programm: der Server der Handy-App liefert sie im WLAN
#           aus (/ios/: Seite, version.json, SideStore-Quelle apps.json, IPA).
#           Die passende iPhone-App kommt mit jedem Programm-Update mit; eine
#           neuere laesst sich unter "Handy-App" von GitHub holen oder als
#           Datei waehlen. Die iPhone-App (ab 1.5.0) findet den PC selbst.
#  v1.19.1 - PIN wird beim OEFFNEN der Seite "Geraete" abgefragt, nicht mehr bei
#           jedem Schalten. Ohne PIN ist die Seite nicht sichtbar (Sperrflaeche);
#           falsche PIN / Abbrechen = zurueck zur Uebersicht. Beim Verlassen der
#           Seite wird wieder gesperrt ("Sperren" geht sofort). Handy-App genauso:
#           Seite Geraete zeigt erst nach PIN die Liste.
#  v1.19.0 - PIN-Schutz der Seite "Geraete": 6-stellige PIN, wird im Setup
#           festgelegt (sonst beim ersten Schalten). Geraete an-/ausschalten
#           (einzeln und alle) nur mit PIN - am PC und in der Handy-App. Nach
#           richtiger PIN 2 Minuten entsperrt, "Sperren", "PIN aendern"; nach 5
#           Fehlversuchen 5 Minuten Sperre. Gespeichert nur als PBKDF2-Hash.
#           Drucker erweitert: neue Seite "Druck-Einstellungen" - alle Druck-
#           Faehigkeiten per IPP (Papierfach, -groesse, -sorte, beidseitig, Farbe,
#           Qualitaet, Ausrichtung, Skalierung, Aufloesung, Ausgabefach, Kopien),
#           Datei drucken mit diesen Einstellungen, Testseite, und die Druck- und
#           Geraete-Einstellungen im Geraet aus der Web Config (Papierquellen,
#           Energie/Ruhezustand, Ton, Bedienfeld, Datum/Uhrzeit, Leise-Modus).
#  v1.18.1 - Drucker: neue Seite "Scan-Einstellungen" - alle Scan-Einstellungen,
#           die das Geraet kann, direkt aus dem Drucker gelesen (eSCL/AirScan):
#           Quelle (Vorlagenglas, Einzug ein-/beidseitig), Art der Vorlage,
#           Farbmodus, Aufloesung, Dateiformat, Papier-/Scangroesse inkl. eigener
#           Masse und Versatz, Farbraum, Schwarzweiss-Wiedergabe, Bildregler
#           (Helligkeit, Kontrast, Schaerfe, Schwellwert, Lichter, Schatten,
#           Rauschen, Gamma, Kompression - soweit vorhanden), Leerseiten,
#           Ablage, Dateiname. Scannen direkt aus dem Programm (mehrere Seiten
#           als eine PDF). Dazu die Scan-Einstellungen im Geraet aus der Web
#           Config (als Admin): Netzwerkscan, WSD, Document Capture Pro,
#           Kontakte, Voreinstellungen - jede Seite mit allen Feldern aenderbar.
#           Die iPhone-App bleibt die eigene App (v1.4.0 mit derselben Funktion).
#  v1.18.0 - Lizenzschluessel (Pfeiffer-Lizenzsystem, Produkt PY-STUDIOCONTROL):
#           ohne gueltigen Schluessel erscheint beim Start nur das Fenster
#           "Lizenzschluessel", die Handy-App ist gesperrt. Info & Update >
#           Lizenzschluessel: Stand, Schluessel wechseln, Rechner-Kennung (MAC).
#           Nachpruefung jede Stunde, Hinweis 30 Tage vor Ablauf. Scharf
#           schalten mit Pfeiffer Lizenz Keygen ab 1.4.0, Reiter "Programm
#           lizenzieren" (die .scupdate oder den Programmordner waehlen).
#           Handbuch im Programm: neues Kapitel Lizenzschluessel.
#  v1.17.0 - Handy-App wie bei den anderen Pfeiffer-Audio-Programmen: das
#           Programm stellt sie selbst im WLAN bereit (Seite "Handy-App", QR-
#           Code, Zugriffscode). Am iPhone "Zum Home-Bildschirm" - laeuft nicht
#           ab, keine Installation. Alles geht ueber das Programm am PC und ist
#           immer synchron; die Geraeteseiten werden vom PC gespiegelt.
#           Ersetzt die bisherige eigene iPhone-App (die nach 7 Tagen ablief).
#  v1.16.0 - Nach den aktuellen Vorgaben: Lizenz und Copyright (Startbild,
#           Info & Update, Handbuch, Setup), Handbuch im Programm (F1 und
#           Knopf unter Info & Update), Lizenzvertrag im Programm, eigenes
#           Setup (ohne Administratorrechte, Python wird mitgeliefert,
#           Einstellungen der bisherigen EXE werden uebernommen).
#  v1.15.0 - Startbild wie bei den anderen Pfeiffer-Audio-Programmen (PA CAD):
#           das allererste Bild beim Programmstart, oben "Pfeiffer Audio",
#           gross "Studio Control App", darunter "wird gestartet ..." und die
#           Version. Es bleibt stehen, bis das Hauptfenster fertig aufgebaut
#           ist (mindestens 1,2 s), danach erscheint das Programm.
#  v1.14.0 - Neue Seite "Geraete": jedes Geraet (Switch, Fritz!Box, Speedport,
#           Speedtest, ClickShare, Mics, Beamer, Drucker, Touchpanel,
#           Steckdosen) einzeln aktivieren oder deaktivieren, dazu "Alle
#           aktivieren" / "Alle deaktivieren". Deaktiviert = Seite und Kachel
#           ausgeblendet, Modul wird nicht geladen: keine Verbindung, keine
#           Abfrage, kein offener Port (Touchpanel-API, Beamer-Steuerverbindung
#           wird frei). Wirkt sofort, ohne Neustart; Einstellungen der Geraete
#           bleiben erhalten. Merkt sich die Auswahl in geraete_config.json.
#  v1.13.0 - Steckdosen komplett neu: eine Sitzung je Dose (kein Anmelden bei
#           jedem Klick), zwei Tapo-Konten + Kontowahl je Dose, Pruefung der
#           Zugangsdaten ohne zusaetzliche Anmeldeversuche (Konto 1/2,
#           Schreibvarianten, Werkszugaenge aus einer Handshake-Antwort),
#           Sperrpause nach falschen Daten, klare Ursachen (403 = Drittanbieter-
#           Kompatibilitaet, andere Zugangsdaten, schlafender Webserver wird
#           per UDP 20002 geweckt, offline), Diagnose je Dose und fuer alle
#           (Modell, Verschluesselung KLAP/TPAP, Konto-Kennung), Anzeige Name/
#           Modell/Firmware/WLAN/Leistung, alle ein/aus, automatische Abfrage
#           alle 15 s, kein Systemproxy fuer Zugriffe ins eigene Netz.
#  v1.12.0 - Updates ohne neue EXE (wie Pfeiffer-Audio Rechnung): die EXE ist ab
#           jetzt ein fester Starter (StudioControlApp_Start.py). Neue Versionen
#           kommen als Update-Datei (.scupdate) und werden auf der neuen Seite
#           "Info & Update" eingespielt (Datei waehlen oder automatisch in
#           Downloads/Desktop gefunden). Pruefung von Format, Version,
#           Pruefsummen und Programmcode vor dem Einspielen; startet ein Update
#           nicht, schaltet der Starter selbst auf die vorherige Version zurueck;
#           aeltere Versionen wieder aktivierbar. Ablage unter
#           Dokumente\Studio Control App\Programm.
#           Seite Saugroboter (Tapo RV30) komplett entfernt, tapo_vacuum.py wird
#           nicht mehr gebraucht.
#  v1.11.0 - IP-Adressen greifen sofort: nach Enter, Verlassen des Feldes oder 2 s
#           Tipp-Pause speichert jede Seite die neue Adresse und verbindet sich neu
#           bzw. fragt das Geraet neu ab (vorher erst nach Programm-Neustart oder
#           nur ueber Verbinden; Auto-Reconnect, Mics, Saugroboter, Touchpanel-CIP
#           und Drucker-Aktionen blieben an der alten Adresse haengen).
#           Ungueltige Adressen werden gemeldet statt verbunden.
#           Neu: Seite "Uebersicht" mit Kachel je Geraet und Live-Erreichbarkeit
#           (TCP-Port bzw. Ping, alle 20 s, Antwortzeit), Statuspunkt am Symbol in
#           der Seitenleiste, Statuspille + "Neu laden" im Seitentitel,
#           Toast-Meldungen unten im Fenster, Tasten F5 (Seite neu laden),
#           Strg+0 (Uebersicht), Strg+1..9 (Seiten).
#           Drucker: IP aus "Einstellungen" greift sofort, Admin-Sitzung der
#           alten IP wird verworfen. Mics: Verbinden ohne Einfrieren des Fensters.
#  v1.10.1 - Wieder schnell: Start ca. 13 s -> 1,5 s, Reiterwechsel 1-9 s -> unter 0,1 s.
#           Ursache: iOS-Grafiken (Karten, Tasten, Felder) hatten nur 2-8 px Mitte, Tk
#           kachelte grosse Karten aus zehntausenden Alpha-Bildern je Neuzeichnen.
#           apple_nine() verbreitert die Mitte (pixelgleiche Kanten), Grafik-Erzeugung
#           mit Schnellweg, beim Reiterwechsel wird nur der verlassene Layer gesichert.
#  v1.10.0 - Neuer Layer Speedtest: Internet-Geschwindigkeit messen (Cloudflare,
#           mehrere parallele Verbindungen, Anlaufphase ausgeblendet, Ping/Jitter
#           im Leerlauf und unter Last; optional Ookla speedtest.exe), Live-Grafik,
#           Verlauf als CSV, Mittelwert, automatische Wiederholung.
#  v1.9.3 - Gesamtpruefung + Aufraeumen: Drucker sendet Admin-Passwort nie an fremde
#           Server (Formular-Ziel/Umleitung geprueft), Protokoll-Suche findet die
#           Seite ueber Weiterleitungen, IP ueberall normalisiert, Login-Datei beim
#           Beenden geloescht; Beamer: Neuverbinden/IP-Wechsel zuverlaessig, Senden
#           thread-sicher; Mics: Peak/Clip gehen nicht mehr verloren, gespeicherte
#           Kanaele bleiben erhalten; CIP: saubere Neuverbindung, Umlaute, keine
#           haengenden Tasten; Auto-Poll trotz Reiterwechsel; Speedport-Timeout als
#           Fehler; Fritz-Reconnect meldet Fehler; Flickwerk (if True) entfernt.
#  v1.9.2 - Tapo: laeuft jetzt auch ohne pycryptodome/requests in der EXE - AES
#           ueber pycryptodome, sonst cryptography, sonst eingebautes Python-AES;
#           HTTP ueber requests, sonst urllib mit Session-Cookie. Beim Start zeigt
#           das Log den Krypto-Weg und das Ergebnis des Krypto-Selbsttests.
#  v1.9.1 - Noch mehr iPhone: Grosstitel je Seite + "Studio" ueber der Seitenleiste,
#           Symbole mit weissen Glyphen (wie iOS-Einstellungen), Kapsel-Tasten im
#           iOS-Tint-Stil (blaue Schrift, Gefahr = rote Schrift), iOS-Schieberegler
#           mit weissem Knopf, rundere Karten.
#  v1.9.0 - Design im Apple-/iOS-Stil (iPhone-Dunkelmodus): schwarze Flaeche, gruppierte
#           Karten, runde Tasten, iOS-Schalter statt Haken, runde Eingabefelder,
#           Segment-Reiter, Seitenleiste mit farbigen Symbolen, schmale runde
#           Scrollleisten, Apple-Systemfarben, dunkle Windows-Titelleiste.
#  v1.8.2 - Drucker: Admin-Anmeldung - Schema-Feld "http://" erzeugte kaputte URLs
#           (http://://ip) -> Schema/IP werden normalisiert; Login-Suche folgt den
#           JavaScript-/Meta-Weiterleitungen der Epson-Startseite und prueft die
#           bekannten Web-Config-Seiten direkt; Passwort-Aendern-Formulare werden
#           uebersprungen; Log zeigt gepruefte Seiten mit HTTP-Status.
#  v1.8.1 - Mics: Meter fuer alle 4 Mikrofone + Ausgang (Peak mit Peak-Hold, RMS, dBFS,
#           Clip-LED), eigener Eingangskanal je Mic; Vol-/Akku-Meter je Kanalzug und
#           Master-Meter aus dem Stegos-Feedback.
#  v1.8.0 - Bug-Check: Mics-Verbindungsabbruch erkannt, ASIO-Stream-Leck, Saugroboter
#           Verbrauchsmaterial + Thread-sicherer Worker + Zeitplan-Schluessel, Tapo
#           error_code als Fehler, Beamer-Regler-Rueckmeldung thread-sicher, Drucker:
#           Admin-Passwort nur an den Drucker-Host, sichere Bestaetigungsformulare,
#           keine Doppel-Reinigung, Formular-Parser, Ein/Aus-Erkennung, Tintenbalken;
#           Touchpanel: Monitor leeren, CIP-Paketpuffer, Umlaute in Serials, kein
#           Doppelstart; Switch: Poll-Sperre, PVID Unsigned32; Auto-Poll ohne
#           Warnfenster; save_state erhaelt alle Keys; zentrales Mausrad.
#  v1.7.9 - Layouts: jeder Layer in Scrollbereich (senkrecht/waagerecht), Fenstergroesse
#           passt sich dem Bildschirm an (auch Windows-Skalierung); breite Leisten
#           brechen um, Tabellen/Texte auf Bildschirmbreite, Beamer-Reiter als
#           umbrechende Tasten, Drucker-Kopf zweizeilig, Tapo-Tabelle korrigiert.
#  v1.7.8 - Mics: Geraeteliste leer seit v1.7.5 - Ursache fehlendes @staticmethod an
#           _hostapi_name (bei einem Layout-Umbau verloren). Behoben; Kanal-Layout
#           auf den Stand vor dem abgebrochenen Umbau zurueckgesetzt.
#  v1.7.7 - Drucker: Protokolle & Ports per Web Config freischalten (Admin, "Alle
#           aktivieren" + Uebernehmen, danach Port-Scan).
#           Drucker als Admin: automatische Admin-Anmeldung an der Web Config
#           nach dem Verbinden (Formular wird selbst gesucht), Pille "Admin
#           angemeldet", Web-Konsole nutzt die Admin-Session, IPP immer mit
#           Admin-Zugang, "Web Config als Admin oeffnen" meldet den Browser an.
#  v1.7.6 - Mics: leere Geraeteliste mit ASIO behoben (kein PortAudio-Neustart beim
#           Programmstart, Fehlermeldung wird nicht mehr ueberschrieben, Diagnose
#           Geraete/Treiber in der Statuszeile, Haken "ASIO verwenden").
#  v1.7.5 - Programm heisst jetzt "Studio Control App" (StudioControlApp.exe).
#           Mics: Pegelmessung immer mit 48 kHz (STG_SAMPLERATE); Layout
#           schmaler (832 statt 1261 px) + scrollbar, passt auf kleine Bildschirme.
#           Konfigurationsdateien behalten ihre Namen (Einstellungen bleiben).
#  v1.7.4 - Stegos-Pegelmessung: ASIO aktiviert (Dante Virtual Soundcard),
#           Kanalwahl bis 64, Host-API in der Geraeteliste, Geraet/Kanaele werden
#           gespeichert, Liste erkennt neu gestartete Geraete.
#  v1.7.3 - Drucker-Wartung: dritter Sendeweg IPP Print-Job (Port 631), da LPR 515
#           und RAW 9100 am WF-7830 abgeschaltet sind (WinError 10061). Automatik
#           LPR > IPP > RAW. Blattzaehler -1 wird ausgeblendet.
#  v1.7.2 - Drucker-Wartung korrigiert: Befehle jetzt als LPR-Job (Port 515,
#           Queue PASSTHRU) mit den Bytefolgen von epson_print_conf (v1.7.1
#           sendete roh an 9100 -> vom WF-7830 ignoriert). Neu: Power-Reinigung,
#           Druckerstatus per SNMP (EPSON-CTRL st), Statusbeobachtung nach
#           jedem Befehl, Sendeweg waehlbar, IPP mit Auto-Pfad/HTTPS.
#  v1.7.1 - Drucker: neuer Layer "Wartung / Bedienfeld" (Duesentest,
#           Kopfreinigung, Statusblatt, Papiereinzug, IPP-Auftragssteuerung:
#           Jobs anzeigen/abbrechen, Pause/Fortsetzen, Drucker identifizieren)
#  v1.7.0 - Erweiterungen je Hersteller/Layer (Auswahl je Modul, siehe
#           StudioControlApp_Doku.pdf fuer Details):
#             Tapo Steckdosen : Energiemonitor (P110, getEnergyUsage)
#             Saugroboter     : Verbrauchsmaterial-Anzeige + Reset
#             Stegos          : Presets (Snapshot/Recall je Kanal)
#             Drucker         : Tinten-Schwellenwarnung (konfigurierbar)
#             Switch          : VLAN (PVID) je Port + LLDP-Nachbarn
#             ClickShare      : Standby-Kommando
#             Touchpanel      : Szenen-Presets (Relais-Kombinationen)
#             Fritz!Box       : Portfreigaben-Verwaltung (TR-064)
#             Speedport       : Verbindungs-Historie (Status-Log + Export)
#
#  Fasst die bisherigen Einzeltools unter einem Dach zusammen. Jeder
#  Haupt-Reiter ist ein eigenstaendiger Layer mit EIGENER Verbindung und
#  eigenen Zugangsdaten - es aendert sich am Verhalten der Module nichts,
#  es gibt nur ein Fenster statt vier Programmen.
#
#  Haupt-Reiter (Layer):
#    * Beamer         -  Sharp XG-PH50X (RS-232C over TCP, Login + FIFO)
#    * Tapo Steckdosen-  TP-Link Tapo P100/P105/P110... (KLAP) + Scanner
#    * Stegos         -  Beyerdynamic Stegos RS ueber CP3-Bridge (TCP ASCII)
#
#  Alle Buttons/Funktionen der Originalprogramme sind enthalten.
#
#  EXE:  build_StudioControlApp_vX.Y.Z.bat (PyInstaller, StudioControlApp.exe)
#  Abh.: optional requests, pycryptodome (Tapo; eingebaute Ersatzwege vorhanden)
#        sounddevice, numpy            (Stegos Pegelmessung, optional)
#  Kommentare ASCII-only.
# ============================================================================

import os
import re
import sys
import json
import math
import time
import queue
import socket
import struct
import asyncio
import hashlib
import threading
import webbrowser
import configparser
import datetime as dt

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText

APP_NAME = "Studio Control App"
VERSION = "1.20.0"
COPYRIGHT = "Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten."
LICENSE_NOTE = ("Nutzung nur mit einer von T. Pfeiffer erteilten Lizenz. Unerlaubte Nutzung ist eine "
                "Urheberrechtsverletzung und strafbar (\u00a7\u00a7 106, 108a UrhG).")
EULA_VER = "1.1.0"
HANDBOOK_FILE = "StudioControlApp_Handbuch.pdf"
EULA_FILE = "Lizenzvertrag_T_Pfeiffer.pdf"

# Optionale Abhaengigkeiten (jeweils weich - Modul faellt sauber aus)
try:
    import requests
except ImportError:
    requests = None

# v1.9.2: AES fuer Tapo (KLAP) mit drei Wegen - pycryptodome, sonst
# 'cryptography', sonst reines Python (langsamer, aber ohne Zusatzmodul).
TAPO_CRYPTO = "pycryptodome"
try:
    from Crypto.Cipher import AES
    AES.new(b"\0" * 16, AES.MODE_CBC, b"\0" * 16)        # Funktionstest
except Exception:
    AES = None


class _AesCbcShim(object):
    """Minimal-Ersatz fuer Crypto.Cipher.AES (nur MODE_CBC, Daten bereits gepolstert)."""
    MODE_CBC = 2

    def __init__(self, impl):
        self._impl = impl

    def new(self, key, mode, iv):
        return self._impl(key, iv)


if AES is None:
    try:
        from cryptography.hazmat.primitives.ciphers import Cipher as _CgCipher
        from cryptography.hazmat.primitives.ciphers import algorithms as _CgAlg
        from cryptography.hazmat.primitives.ciphers import modes as _CgModes

        class _CgCbc(object):
            def __init__(self, key, iv):
                self._c = _CgCipher(_CgAlg.AES(key), _CgModes.CBC(iv))

            def encrypt(self, data):
                e = self._c.encryptor()
                return e.update(data) + e.finalize()

            def decrypt(self, data):
                d = self._c.decryptor()
                return d.update(data) + d.finalize()
        AES = _AesCbcShim(_CgCbc)
        TAPO_CRYPTO = "cryptography"
    except Exception:
        AES = None

if AES is None:
    def _aes_tables():
        sbox = [0] * 256
        inv = [0] * 256
        p = q = 1
        while True:
            p = p ^ ((p << 1) & 0xFF) ^ (0x1B if p & 0x80 else 0)
            q ^= q << 1
            q ^= q << 2
            q ^= q << 4
            q &= 0xFF
            if q & 0x80:
                q ^= 0x09
            x = q ^ ((q << 1) | (q >> 7)) ^ ((q << 2) | (q >> 6)) ^ ((q << 3) | (q >> 5)) ^ ((q << 4) | (q >> 4))
            x = (x & 0xFF) ^ 0x63
            sbox[p] = x
            inv[x] = p
            if p == 1:
                break
        sbox[0] = 0x63
        inv[0x63] = 0
        return sbox, inv

    _SB, _ISB = _aes_tables()

    def _xt(a):
        return ((a << 1) ^ 0x1B) & 0xFF if a & 0x80 else a << 1

    def _mul(a, b):
        r = 0
        while b:
            if b & 1:
                r ^= a
            a = _xt(a)
            b >>= 1
        return r

    class _PyAesCbc(object):
        """Reines Python-AES-128/256-CBC (fuer kurze Tapo-Nachrichten ausreichend schnell)."""

        def __init__(self, key, iv):
            self.iv = bytes(iv)
            nk = len(key) // 4
            self.nr = nk + 6
            w = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
            rcon = 1
            for i in range(nk, 4 * (self.nr + 1)):
                t = list(w[i - 1])
                if i % nk == 0:
                    t = t[1:] + t[:1]
                    t = [_SB[b] for b in t]
                    t[0] ^= rcon
                    rcon = _xt(rcon)
                elif nk > 6 and i % nk == 4:
                    t = [_SB[b] for b in t]
                w.append([w[i - nk][j] ^ t[j] for j in range(4)])
            self.rk = [sum((w[4 * r + c] for c in range(4)), []) for r in range(self.nr + 1)]

        def _enc_block(self, b):
            s = [b[i] ^ self.rk[0][i] for i in range(16)]
            for rnd in range(1, self.nr + 1):
                s = [_SB[x] for x in s]
                s = [s[(i + 4 * (i % 4)) % 16] for i in range(16)]
                if rnd != self.nr:
                    m = []
                    for c in range(4):
                        a0, a1, a2, a3 = s[4 * c:4 * c + 4]
                        m += [_xt(a0) ^ _xt(a1) ^ a1 ^ a2 ^ a3, a0 ^ _xt(a1) ^ _xt(a2) ^ a2 ^ a3,
                              a0 ^ a1 ^ _xt(a2) ^ _xt(a3) ^ a3, _xt(a0) ^ a0 ^ a1 ^ a2 ^ _xt(a3)]
                    s = m
                s = [s[i] ^ self.rk[rnd][i] for i in range(16)]
            return bytes(s)

        def _dec_block(self, b):
            s = [b[i] ^ self.rk[self.nr][i] for i in range(16)]
            for rnd in range(self.nr - 1, -1, -1):
                s = [s[(i - 4 * (i % 4)) % 16] for i in range(16)]
                s = [_ISB[x] for x in s]
                s = [s[i] ^ self.rk[rnd][i] for i in range(16)]
                if rnd != 0:
                    m = []
                    for c in range(4):
                        a0, a1, a2, a3 = s[4 * c:4 * c + 4]
                        m += [_mul(a0, 14) ^ _mul(a1, 11) ^ _mul(a2, 13) ^ _mul(a3, 9),
                              _mul(a0, 9) ^ _mul(a1, 14) ^ _mul(a2, 11) ^ _mul(a3, 13),
                              _mul(a0, 13) ^ _mul(a1, 9) ^ _mul(a2, 14) ^ _mul(a3, 11),
                              _mul(a0, 11) ^ _mul(a1, 13) ^ _mul(a2, 9) ^ _mul(a3, 14)]
                    s = m
            return bytes(s)

        def encrypt(self, data):
            out, prev = [], self.iv
            for i in range(0, len(data), 16):
                blk = bytes(x ^ y for x, y in zip(data[i:i + 16], prev))
                prev = self._enc_block(blk)
                out.append(prev)
            return b"".join(out)

        def decrypt(self, data):
            out, prev = [], self.iv
            for i in range(0, len(data), 16):
                blk = data[i:i + 16]
                out.append(bytes(x ^ y for x, y in zip(self._dec_block(blk), prev)))
                prev = blk
            return b"".join(out)

    AES = _AesCbcShim(_PyAesCbc)
    TAPO_CRYPTO = "Python (eingebaut)"

# sounddevice: ASIO-faehige PortAudio-DLL laden (v1.7.4). Ohne SD_ENABLE_ASIO
# laedt sounddevice unter Windows die DLL OHNE ASIO - ASIO-Treiber wie die
# Dante Virtual Soundcard tauchen dann gar nicht in der Geraeteliste auf.
# Abschalten (Notfall): Umgebungsvariable STUDIO_NO_ASIO setzen.
AUDIO_ASIO = False
AUDIO_IMPORT_NOTE = ""


def _stg_use_asio_pref():
    """Liest 'use_asio' aus stegos_config.json neben EXE/Skript (Default True).
    Wird VOR dem sounddevice-Import gebraucht, daher eigene Mini-Funktion."""
    try:
        base = os.path.dirname(sys.executable if getattr(sys, "frozen", False)
                               else os.path.abspath(sys.argv[0] or __file__))
        with open(os.path.join(base, "stegos_config.json"), "r", encoding="utf-8") as fh:
            return bool(json.load(fh).get("use_asio", True))
    except Exception:
        return True


try:
    import numpy as _np
    if os.name == "nt" and "STUDIO_NO_ASIO" not in os.environ and _stg_use_asio_pref():
        os.environ.setdefault("SD_ENABLE_ASIO", "1")
    else:
        os.environ.pop("SD_ENABLE_ASIO", None)
    try:
        import sounddevice as _sd
    except Exception as _asio_exc:
        # ASIO-DLL nicht ladbar -> ohne ASIO erneut versuchen
        AUDIO_IMPORT_NOTE = "ASIO-Bibliothek nicht ladbar (%s) - ohne ASIO gestartet" % _asio_exc
        os.environ.pop("SD_ENABLE_ASIO", None)
        sys.modules.pop("sounddevice", None)
        import sounddevice as _sd
    AUDIO_ASIO = "SD_ENABLE_ASIO" in os.environ
    HAVE_AUDIO = True
except Exception:
    HAVE_AUDIO = False



# ============================================================================
# ============================================================================
#  GLOBALES DUNKLES DESIGN  -  angelehnt an das Touchpanel-/UCI-Layout
# ============================================================================
# ============================================================================
#  Ein einziges Farbschema fuer die komplette Anwendung. Deckt sowohl die
#  modernen ttk-Widgets (ueber ttk.Style) als auch die klassischen tk-Widgets
#  (ueber die Option-Datenbank) ab. Wird einmalig in StudioApp aktiviert.
THEME = {                  # v1.9.0: iOS-Dunkelmodus (Apple-Systemfarben)
    "bg":     "#000000",   # Grundflaeche / Fenster
    "panel":  "#000000",   # Seitenflaeche
    "panel2": "#2C2C2E",   # Tasten / Kopfzeilen
    "card":   "#1C1C1E",   # gruppierte Karten / Tabellen
    "input":  "#2C2C2E",   # Eingabefelder / Terminals
    "ink":    "#FFFFFF",   # Haupttext
    "mut":    "#8E8E93",   # Sekundaertext
    "line":   "#38383A",   # Trennlinien
    "line2":  "#48484A",   # kraeftigere Linien
    "acc":    "#0A84FF",   # Akzent systemBlue
    "acc2":   "#0A84FF",   # Akzent (Drucker)
    "ok":     "#30D158",   # systemGreen
    "warn":   "#FF9F0A",   # systemOrange
    "bad":    "#FF453A",   # systemRed
    "on_txt": "#FFFFFF",   # Text auf Akzent
}


def apply_touch_theme(root):
    """Legt das dunkle Touchpanel-Design global fuer ttk und tk fest."""
    T = THEME
    try:
        root.configure(bg=T["bg"])
    except Exception:
        pass
    FONT = "Segoe UI" if os.name == "nt" else "DejaVu Sans"

    # ---- klassische tk-Widgets ueber die Option-Datenbank -----------------
    oa = root.option_add
    for cls in ("Frame", "Labelframe", "Toplevel"):
        oa("*%s.background" % cls, T["panel"])
    oa("*Label.background", T["panel"]);        oa("*Label.foreground", T["ink"])
    oa("*Canvas.background", T["card"]);         oa("*Canvas.highlightBackground", T["line"])
    oa("*Entry.background", T["input"]);         oa("*Entry.foreground", T["ink"])
    oa("*Entry.insertBackground", T["ink"]);     oa("*Entry.highlightColor", T["acc"])
    oa("*Entry.disabledBackground", T["panel"]); oa("*Entry.readonlyBackground", T["input"])
    oa("*Text.background", T["input"]);          oa("*Text.foreground", T["ink"])
    oa("*Text.insertBackground", T["ink"]);      oa("*Text.highlightBackground", T["line"])
    oa("*Listbox.background", T["input"]);       oa("*Listbox.foreground", T["ink"])
    oa("*Listbox.selectBackground", T["acc"]);   oa("*Listbox.selectForeground", T["on_txt"])
    oa("*Button.background", T["panel2"]);       oa("*Button.foreground", T["ink"])
    oa("*Button.activeBackground", T["line2"]);  oa("*Button.activeForeground", T["ink"])
    oa("*Button.highlightBackground", T["panel"])
    oa("*Checkbutton.background", T["panel"]);   oa("*Checkbutton.foreground", T["ink"])
    oa("*Checkbutton.activeBackground", T["panel"]); oa("*Checkbutton.activeForeground", T["ink"])
    oa("*Checkbutton.selectColor", T["input"])
    oa("*Radiobutton.background", T["panel"]);   oa("*Radiobutton.foreground", T["ink"])
    oa("*Radiobutton.activeBackground", T["panel"]); oa("*Radiobutton.selectColor", T["input"])
    oa("*Menu.background", T["panel2"]);         oa("*Menu.foreground", T["ink"])
    oa("*Menu.activeBackground", T["acc"]);      oa("*Menu.activeForeground", T["on_txt"])
    oa("*Spinbox.background", T["input"]);       oa("*Spinbox.foreground", T["ink"])
    oa("*Spinbox.insertBackground", T["ink"])
    oa("*Scale.background", T["panel"]);         oa("*Scale.troughColor", T["input"])
    oa("*Scale.foreground", T["ink"])

    # ---- moderne ttk-Widgets ueber ttk.Style ------------------------------
    st = ttk.Style(root)
    try:
        st.theme_use("clam")
    except Exception:
        pass
    st.configure(".", background=T["panel"], foreground=T["ink"],
                 fieldbackground=T["input"], bordercolor=T["line"],
                 lightcolor=T["panel2"], darkcolor=T["bg"],
                 troughcolor=T["bg"], focuscolor=T["acc"],
                 insertcolor=T["ink"], font=(FONT, 10))
    st.configure("TFrame", background=T["panel"])
    st.configure("TLabelframe", background=T["panel"], bordercolor=T["line"],
                 relief="solid", borderwidth=1)
    st.configure("TLabelframe.Label", background=T["panel"], foreground=T["acc"],
                 font=(FONT, 9, "bold"))
    st.configure("TLabel", background=T["panel"], foreground=T["ink"])
    st.configure("TButton", background=T["panel2"], foreground=T["ink"],
                 bordercolor=T["line2"], focusthickness=1, focuscolor=T["acc"],
                 padding=(10, 6), relief="flat")
    st.map("TButton",
           background=[("disabled", T["panel"]), ("pressed", T["acc"]),
                       ("active", T["line2"])],
           foreground=[("disabled", T["mut"]), ("pressed", T["on_txt"])])
    st.configure("TEntry", fieldbackground=T["input"], foreground=T["ink"],
                 bordercolor=T["line2"], insertcolor=T["ink"], padding=4)
    st.map("TEntry", fieldbackground=[("disabled", T["panel"]),
                                      ("readonly", T["input"])])
    st.configure("TCombobox", fieldbackground=T["input"], background=T["panel2"],
                 foreground=T["ink"], arrowcolor=T["ink"], bordercolor=T["line2"],
                 padding=3)
    st.map("TCombobox",
           fieldbackground=[("readonly", T["input"]), ("disabled", T["panel"])],
           foreground=[("readonly", T["ink"]), ("disabled", T["mut"])])
    oa("*TCombobox*Listbox.background", T["input"])
    oa("*TCombobox*Listbox.foreground", T["ink"])
    oa("*TCombobox*Listbox.selectBackground", T["acc"])
    oa("*TCombobox*Listbox.selectForeground", T["on_txt"])
    st.configure("TCheckbutton", background=T["panel"], foreground=T["ink"])
    st.map("TCheckbutton", background=[("active", T["panel"])],
           indicatorcolor=[("selected", T["acc"]), ("!selected", T["input"])],
           foreground=[("disabled", T["mut"])])
    st.configure("TRadiobutton", background=T["panel"], foreground=T["ink"])
    st.map("TRadiobutton", background=[("active", T["panel"])],
           indicatorcolor=[("selected", T["acc"]), ("!selected", T["input"])])
    st.configure("TNotebook", background=T["bg"], bordercolor=T["line"],
                 tabmargins=(4, 4, 4, 0))
    st.configure("TNotebook.Tab", background=T["panel"], foreground=T["mut"],
                 padding=(14, 8), bordercolor=T["line"])
    st.map("TNotebook.Tab",
           background=[("selected", T["panel2"]), ("active", T["card"])],
           foreground=[("selected", T["ink"])],
           expand=[("selected", (1, 1, 1, 0))])
    # Senkrechte "Layer-Bank" links (Tabs von oben nach unten, alle gleich gross)
    MONO = "Consolas" if os.name == "nt" else "DejaVu Sans Mono"
    st.configure("Left.TNotebook", background=T["bg"], borderwidth=0,
                 tabposition="wn", tabmargins=(0, 2, 0, 2))
    st.configure("Left.TNotebook.Tab", background=T["panel"], foreground=T["mut"],
                 bordercolor=T["line"], padding=(14, 12), anchor="w",
                 font=(MONO, 11, "bold"))
    st.map("Left.TNotebook.Tab",
           background=[("selected", T["panel2"]), ("active", T["card"])],
           foreground=[("selected", T["acc"])])
    st.configure("Treeview", background=T["card"], fieldbackground=T["card"],
                 foreground=T["ink"], bordercolor=T["line"], rowheight=24)
    st.map("Treeview", background=[("selected", T["acc"])],
           foreground=[("selected", T["on_txt"])])
    st.configure("Treeview.Heading", background=T["panel2"], foreground=T["ink"],
                 relief="flat", font=(FONT, 9, "bold"))
    st.map("Treeview.Heading", background=[("active", T["line2"])])
    for sb in ("TScrollbar", "Vertical.TScrollbar", "Horizontal.TScrollbar"):
        st.configure(sb, background=T["panel2"], troughcolor=T["bg"],
                     bordercolor=T["bg"], arrowcolor=T["ink"])
        st.map(sb, background=[("active", T["line2"])])
    st.configure("TScale", background=T["panel"], troughcolor=T["input"])
    st.configure("TProgressbar", background=T["acc"], troughcolor=T["input"],
                 bordercolor=T["line"])
    st.configure("TSeparator", background=T["line"])
    st.configure("TPanedwindow", background=T["bg"])

    # ---- Label-Varianten (Tasten-Varianten kommen aus dem Apple-Stil) -----
    st.configure("Dim.TLabel", background=T["panel"], foreground=T["mut"])
    st.configure("OK.TLabel", background=T["panel"], foreground=T["ok"])
    st.configure("Warn.TLabel", background=T["panel"], foreground=T["warn"])
    st.configure("Bad.TLabel", background=T["panel"], foreground=T["bad"])
    st.configure("Acc.TLabel", background=T["panel"], foreground=T["acc"])
    try:
        apply_apple_style(root, st)
    except Exception as exc:
        print("[STYLE] Apple-Stil nicht anwendbar: %s" % exc)
    return st


# ============================================================================
#  APPLE-STIL (v1.9.0) - iOS/iPhone-Dunkelmodus: schwarze Flaeche, gruppierte
#  Karten #1C1C1E, runde Pill-Tasten, iOS-Schalter, runde Eingabefelder,
#  System-Farben (Blau #0A84FF, Gruen #30D158, Rot #FF453A, Orange #FF9F0A).
#  Alle Formen werden zur Laufzeit als PNG mit Alphakanal erzeugt (kein Pillow).
# ============================================================================
APPLE = {
    "bg": "#000000", "card": "#1C1C1E", "fill": "#2C2C2E", "fill2": "#3A3A3C",
    "fill3": "#48484A", "sep": "#38383A", "label": "#FFFFFF", "label2": "#8E8E93",
    "blue": "#0A84FF", "blue_hi": "#409CFF", "blue_dn": "#0060DF",
    "green": "#30D158", "red": "#FF453A", "red_hi": "#FF6961", "red_dn": "#D70015",
    "orange": "#FF9F0A", "yellow": "#FFD60A", "teal": "#64D2FF", "indigo": "#5E5CE6",
    "purple": "#BF5AF2", "pink": "#FF375F", "gray": "#8E8E93",
}
_APPLE_IMG = {}          # Referenzen halten (sonst loescht Tk die Bilder)


def _hex_rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _png_bytes(w, h, px):
    """px: Liste von Zeilen, jede Zeile bytes RGBA (w*4) -> PNG-Datei als bytes."""
    import zlib
    import struct

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + row for row in px)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def _rr_cov(x, y, x0, y0, x1, y1, r):
    """1 wenn Punkt (x,y) im abgerundeten Rechteck liegt, sonst 0."""
    if x < x0 or x > x1 or y < y0 or y > y1:
        return 0
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    dx, dy = x - cx, y - cy
    return 1 if dx * dx + dy * dy <= r * r else 0


def _apple_rows(w, h, layers, ss=3):
    """Pixelzeilen (RGBA-bytes) fuer apple_shape/apple_nine."""
    rows = []
    n = float(ss * ss)
    cols = [(_hex_rgb(L[5]), (L[6] if len(L) > 6 else 1.0)) for L in layers]
    for py in range(h):
        row = bytearray()
        for px in range(w):
            r = g = b = a = 0.0
            for (x0, y0, x1, y1, rad, _c), (rgb, al) in zip([L[:6] for L in layers], cols):
                # v1.10.1 Schnellweg: Pixel ganz ausserhalb / ganz im Inneren (ohne Ecke)
                if px + 1 <= x0 or px >= x1 or py + 1 <= y0 or py >= y1:
                    continue
                if (px >= x0 and px + 1 <= x1 and py >= y0 and py + 1 <= y1
                        and ((px >= x0 + rad and px + 1 <= x1 - rad)
                             or (py >= y0 + rad and py + 1 <= y1 - rad))):
                    cov = ss * ss
                else:
                    cov = 0
                for sy in (range(ss) if not cov else ()):
                    yy = py + (sy + 0.5) / ss
                    for sx in range(ss):
                        cov += _rr_cov(px + (sx + 0.5) / ss, yy, x0, y0, x1, y1, rad)
                if cov:
                    f = cov / n * al
                    # "over"-Komposition (vormultipliziert)
                    r = rgb[0] * f + r * (1 - f)
                    g = rgb[1] * f + g * (1 - f)
                    b = rgb[2] * f + b * (1 - f)
                    a = f + a * (1 - f)
            if a > 0:
                row += bytes((min(255, int(r / a + 0.5)), min(255, int(g / a + 0.5)),
                              min(255, int(b / a + 0.5)), min(255, int(a * 255 + 0.5))))
            else:
                row += b"\x00\x00\x00\x00"
        rows.append(bytes(row))
    return rows


def _apple_img(w, h, rows):
    import base64
    img = tk.PhotoImage(data=base64.b64encode(_png_bytes(w, h, rows)), format="png")
    _APPLE_IMG[id(img)] = img
    return img


def apple_shape(w, h, layers, ss=3):
    """Zeichnet Ebenen [(x0,y0,x1,y1,r,'#rrggbb'[,alpha]), ...] mit Kantenglaettung
    -> tk.PhotoImage (PNG mit Alpha)."""
    return _apple_img(w, h, _apple_rows(w, h, layers, ss))


def apple_nine(w, h, layers, border, gx=120, gy=120):
    """Wie apple_shape, aber fuer ttk-Bildelemente mit border (9-Slice):
    v1.10.1: Tk KACHELT die Mitte des Bildes. Bei 32x32 mit border 14 war die Mitte
    nur 4x4 px -> eine grosse Karte = zehntausende Alpha-Kacheln je Neuzeichnen
    (Programm traege). Hier wird die einfarbige Mitte nachtraeglich um gx/gy px
    verbreitert -> nur noch eine Handvoll Kacheln. Kanten bleiben pixelgleich.
    Rueckgabe: (Bild, Mindestbreite, Mindesthoehe) - die Mindestgroesse muss dem
    Element als width/height mitgegeben werden (sonst waere es so gross wie das Bild)."""
    bl, bt, br, bb = (border, border, border, border) if isinstance(border, int) else border
    rows = _apple_rows(w, h, layers)
    if w - bl - br <= 0:
        gx = 0
    if h - bt - bb <= 0:
        gy = 0
    out = []
    for row in rows:
        mid = row[bl * 4:(bl + 1) * 4] if gx else b""
        out.append(row[:(w - br) * 4] + mid * gx + row[(w - br) * 4:])
    if gy:
        out = out[:h - bb] + [out[bt]] * gy + out[h - bb:]
    return _apple_img(w + gx, h + gy, out), w, h


def _apple_chevron(color, w=16, h=16):
    """Kleiner Pfeil nach unten (Combobox)."""
    import base64
    rgb = _hex_rgb(color)
    pts = [(4.5, 6.5, 8.0, 10.0), (8.0, 10.0, 11.5, 6.5)]
    rows = []
    for py in range(h):
        row = bytearray()
        for px in range(w):
            best = 0.0
            for sy in range(3):
                for sx in range(3):
                    x = px + (sx + 0.5) / 3.0
                    y = py + (sy + 0.5) / 3.0
                    for (ax, ay, bx, by) in pts:
                        vx, vy = bx - ax, by - ay
                        t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)))
                        dx, dy = x - (ax + t * vx), y - (ay + t * vy)
                        if dx * dx + dy * dy <= 0.85 * 0.85:
                            best += 1
                            break
            a = int(255 * best / 9.0)
            row += bytes((rgb[0], rgb[1], rgb[2], a))
        rows.append(bytes(row))
    img = tk.PhotoImage(data=base64.b64encode(_png_bytes(w, h, rows)), format="png")
    _APPLE_IMG[id(img)] = img
    return img


def apple_font_family(root):
    try:
        import tkinter.font as tkfont
        fams = set(tkfont.families(root))
    except Exception:
        fams = set()
    for f in ("SF Pro Text", "SF Pro Display", "SF Pro", ".AppleSystemUIFont",
              "Segoe UI Variable Text", "Segoe UI Variable Display", "Segoe UI",
              "Helvetica Neue", "Inter", "DejaVu Sans"):
        if f in fams:
            return f
    return "Segoe UI" if os.name == "nt" else "DejaVu Sans"


# Glyphen der Seitenleisten-Symbole (Koordinaten fuer 20 px; "W" = weiss, "C" = Symbolfarbe)
APPLE_GLYPHS = {
    "Switch": [(4.5, 5.5, 15.5, 7.2, 0.8, "W"), (4.5, 9.2, 15.5, 10.9, 0.8, "W"),
               (4.5, 12.9, 15.5, 14.6, 0.8, "W")],
    "Fritz!Box": [(6, 4.5, 7.4, 11, 0.7, "W"), (12.6, 4.5, 14, 11, 0.7, "W"),
                  (3.8, 10.5, 16.2, 15.5, 2.2, "W"), (5.8, 12.4, 7.4, 13.8, 0.8, "C")],
    "Speedport": [(3.8, 3.8, 16.2, 16.2, 6.2, "W"), (5.4, 5.4, 14.6, 14.6, 4.6, "C"),
                  (9.3, 3.8, 10.7, 16.2, 0.7, "W"), (3.8, 9.3, 16.2, 10.7, 0.7, "W")],
    "ClickShare": [(3.2, 4.5, 16.8, 13.5, 2, "W"), (4.8, 6, 15.2, 12, 1, "C"),
                   (7.5, 14.4, 12.5, 15.8, 0.7, "W")],
    "Mics": [(7.4, 3.2, 12.6, 11.8, 2.6, "W"), (9.4, 11.5, 10.6, 15, 0.5, "W"),
             (6.8, 14.8, 13.2, 16.2, 0.7, "W")],
    "Beamer": [(3.2, 6.8, 16.8, 13.8, 2.4, "W"), (10.8, 8.3, 15, 12.5, 2.1, "C"),
               (12, 9.5, 13.8, 11.3, 0.9, "W")],
    "Drucker": [(6, 3.6, 14, 8, 0.8, "W"), (3.2, 7.4, 16.8, 13.4, 2, "W"),
                (6, 11.2, 14, 16.2, 0.8, "W"), (6, 11.2, 14, 12, 0, "C")],
    "Touchpanel": [(5, 3.2, 15, 16.8, 2.2, "W"), (6.3, 4.6, 13.7, 13.8, 1, "C"),
                   (9.3, 14.5, 10.7, 15.9, 0.7, "W")],
    "Steckdosen": [(3.6, 3.6, 16.4, 16.4, 6.4, "W"), (7.1, 8.2, 8.7, 11.8, 0.7, "C"),
                   (11.3, 8.2, 12.9, 11.8, 0.7, "C")],
    "Saugroboter": [(3.2, 3.2, 16.8, 16.8, 6.8, "W"), (4.9, 4.9, 15.1, 15.1, 5.1, "C"),
                    (8.6, 6, 11.4, 8.8, 1.4, "W"), (6.5, 11.6, 13.5, 13, 0.7, "W")],
    # Tacho: Ring, unten offen, Nadel nach rechts oben
    "Handy": [(6.0, 2.4, 14.0, 17.6, 2.0, "W"), (7.3, 4.0, 12.7, 14.4, 0.8, "C"),
              (9.2, 15.2, 10.8, 16.6, 0.6, "C")],
    "Update": [(9.0, 3.4, 11.0, 11.6, 1.0, "W"), (6.6, 8.6, 13.4, 11.0, 1.2, "W"),
               (8.0, 10.4, 12.0, 12.8, 1.2, "W"), (4.0, 14.0, 16.0, 16.2, 1.1, "W"),
               (4.0, 11.6, 5.8, 16.2, 0.9, "W"), (14.2, 11.6, 16.0, 16.2, 0.9, "W")],
    "Speedtest": [(3.2, 3.6, 16.8, 17.2, 6.8, "W"), (5, 5.4, 15, 15.4, 5, "C"),
                  (4.5, 12.6, 15.5, 17.4, 0, "C"), (9, 9.2, 11, 11.2, 1, "W"),
                  (10.2, 7.4, 11.4, 10.6, 0.6, "W"), (11, 6.6, 12.6, 8.4, 0.7, "W")],
    "Geraete": [(3.4, 4.2, 16.6, 9.4, 2.6, "W"), (11.6, 5.0, 15.8, 8.6, 1.8, "C"),
                (3.4, 10.6, 16.6, 15.8, 2.6, "W"), (4.2, 11.4, 8.4, 15.0, 1.8, "C")],
    "Uebersicht": [(4, 4, 9.3, 9.3, 1.6, "W"), (10.7, 4, 16, 9.3, 1.6, "W"),
                   (4, 10.7, 9.3, 16, 1.6, "W"), (10.7, 10.7, 16, 16, 1.6, "W")],
}


def apple_icon(color, size=20, glyph=None):
    """Farbiges iOS-Einstellungs-Symbol (abgerundetes Quadrat, optional weisse Glyphe)."""
    key = ("icon", color, size, glyph)
    if key not in _APPLE_IMG:
        f = size / 20.0
        layers = [(0.5, 0.5, size - 0.5, size - 0.5, 4.6 * f, color)]
        for (x0, y0, x1, y1, r, c) in APPLE_GLYPHS.get(glyph, []):
            layers.append((x0 * f, y0 * f, x1 * f, y1 * f, r * f, "#FFFFFF" if c == "W" else color))
        _APPLE_IMG[key] = apple_shape(size, size, layers)
    return _APPLE_IMG[key]


def apply_apple_style(root, st):
    A = APPLE
    F = apple_font_family(root)
    APPLE["font"] = F
    st.configure(".", font=(F, 10))

    def pill(c, w=30, h=30, r=15):
        return apple_nine(w, h, [(0.5, 0.5, w - 0.5, h - 0.5, r, c)], 14, 120, 30)[0]

    def relayout(style, old, new):
        def walk(lay):
            out = []
            for name, opts in lay:
                opts = dict(opts)
                if "children" in opts:
                    opts["children"] = walk(opts["children"])
                if name == old:
                    name = new
                out.append((name, opts))
            return out
        st.layout(style, walk(st.layout(style)))

    # ---- Tasten: Pill-Form -------------------------------------------------
    btns = {
        "TButton": (A["fill"], A["fill2"], A["fill3"], A["card"], A["blue"]),
        "Accent.TButton": (A["blue"], A["blue_hi"], A["blue_dn"], A["fill"], "#FFFFFF"),
        "Danger.TButton": ("#3A1A18", "#4A211E", "#5C2925", A["card"], A["red"]),
    }
    for style, (cn, ca, cp, cd, fg) in btns.items():
        el = "Pill%s.border" % style.replace(".", "")
        st.element_create(el, "image", pill(cn), ("disabled", pill(cd)), ("pressed", pill(cp)),
                          ("active", pill(ca)), border=14, padding=(4, 0), sticky="nswe",
                          width=30, height=30)
        st.layout(style, [("Button.background", {"sticky": "nswe"}),
                          (el, {"sticky": "nswe", "children": [
                              ("Button.padding", {"sticky": "nswe", "children": [
                                  ("Button.label", {"sticky": "nswe"})]})]})])
        st.configure(style, background=A["bg"], foreground=fg, padding=(6, 4),
                     font=(F, 10, "bold") if style == "Accent.TButton" else (F, 10),
                     focusthickness=0, borderwidth=0, anchor="center")
        st.map(style, background=[], foreground=[("disabled", A["label2"])])

    # ---- Karten (LabelFrame): gefuellt #1C1C1E, Ueberschrift ausserhalb ----
    card = apple_nine(32, 32, [(0.5, 0.5, 31.5, 31.5, 13, A["card"])], 14, 200, 200)[0]
    st.element_create("Card.border", "image", card, border=14, padding=(5, 4), sticky="nswe",
                      width=32, height=32)
    st.layout("TLabelframe", [("Labelframe.background", {"sticky": "nswe"}),
                              ("Card.border", {"sticky": "nswe"})])
    st.configure("TLabelframe", background=A["bg"], labeloutside=True,
                 labelmargins=(12, 6, 0, 4), borderwidth=0, padding=(1, 1))
    st.configure("TLabelframe.Label", background=A["bg"], foreground=A["label2"],
                 font=(F, 9, "bold"))

    # ---- Eingabefelder rund ------------------------------------------------
    fld = apple_nine(24, 24, [(0.5, 0.5, 23.5, 23.5, 8, A["fill"])], 8, 200, 40)[0]
    fld_f = apple_nine(24, 24, [(0.5, 0.5, 23.5, 23.5, 8, A["blue"]),
                                (2, 2, 22, 22, 6.5, A["fill"])], 8, 200, 40)[0]
    fld_d = apple_nine(24, 24, [(0.5, 0.5, 23.5, 23.5, 8, A["card"])], 8, 200, 40)[0]
    st.element_create("Round.field", "image", fld, ("disabled", fld_d), ("focus", fld_f),
                      border=8, padding=(6, 3), sticky="nswe", width=24, height=24)
    chev = _apple_chevron(A["label2"])
    st.element_create("Chev.Combobox.downarrow", "image", chev, sticky="", padding=(2, 0))
    st.layout("TEntry", [("Entry.background", {"sticky": "nswe"}),
                         ("Round.field", {"sticky": "nswe", "children": [
                             ("Entry.padding", {"sticky": "nswe", "children": [
                                 ("Entry.textarea", {"sticky": "nswe"})]})]})])
    st.layout("TCombobox", [("Combobox.background", {"sticky": "nswe"}),
                            ("Round.field", {"sticky": "nswe", "children": [
                                ("Chev.Combobox.downarrow", {"side": "right", "sticky": "ns"}),
                                ("Combobox.padding", {"sticky": "nswe", "children": [
                                    ("Combobox.textarea", {"sticky": "nswe"})]})]})])
    relayout("TSpinbox", "Spinbox.field", "Round.field")
    for s in ("TEntry", "TCombobox", "TSpinbox"):
        st.configure(s, background=A["bg"], fieldbackground=A["fill"], foreground=A["label"],
                     insertcolor=A["blue"], selectbackground=A["blue"],
                     selectforeground="#FFFFFF", padding=(2, 1), arrowcolor=A["label2"],
                     lightcolor=A["fill"], darkcolor=A["fill"], bordercolor=A["fill"])
        st.map(s, fieldbackground=[], foreground=[("disabled", A["label2"])],
               background=[])
    st.configure("TSpinbox", arrowsize=10)
    st.map("TSpinbox", background=[("active", A["fill2"])])
    root.option_add("*TCombobox*Listbox.background", A["fill"])
    root.option_add("*TCombobox*Listbox.foreground", A["label"])
    root.option_add("*TCombobox*Listbox.selectBackground", A["blue"])
    root.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")
    root.option_add("*TCombobox*Listbox.font", (F, 10))
    root.option_add("*TCombobox*Listbox.borderWidth", 0)
    root.option_add("*TCombobox*Listbox.relief", "flat")

    # ---- Checkbutton = iOS-Schalter, Radiobutton = runder Punkt -----------
    def switch(track, knob_x, dim=1.0):
        return apple_shape(40, 24, [(1, 2, 39, 22, 10, track, dim),
                                    (knob_x - 9, 3, knob_x + 9, 21, 9, "#000000", 0.18 * dim),
                                    (knob_x - 9, 3.5, knob_x + 9, 20.5, 8.5, "#FFFFFF", dim)])
    sw_off = switch("#39393D", 12)
    sw_on = switch(A["green"], 28)
    sw_off_d = switch("#39393D", 12, 0.45)
    sw_on_d = switch(A["green"], 28, 0.45)
    st.element_create("Switch.indicator", "image", sw_off,
                      ("disabled", "selected", sw_on_d), ("disabled", sw_off_d),
                      ("selected", sw_on), sticky="", padding=(0, 0, 8, 0))
    relayout("TCheckbutton", "Checkbutton.indicator", "Switch.indicator")
    st.configure("TCheckbutton", background=A["bg"], foreground=A["label"], padding=(2, 3))
    st.map("TCheckbutton", background=[], foreground=[("disabled", A["label2"])])
    rb_off = apple_shape(20, 20, [(1, 1, 19, 19, 9, "#636366"), (2.6, 2.6, 17.4, 17.4, 7.4, A["fill"])])
    rb_on = apple_shape(20, 20, [(1, 1, 19, 19, 9, A["blue"]), (6.5, 6.5, 13.5, 13.5, 3.5, "#FFFFFF")])
    st.element_create("Round.radio", "image", rb_off, ("selected", rb_on), sticky="",
                      padding=(0, 0, 6, 0))
    relayout("TRadiobutton", "Radiobutton.indicator", "Round.radio")
    st.configure("TRadiobutton", background=A["bg"], foreground=A["label"], padding=(2, 3))
    st.map("TRadiobutton", background=[], foreground=[("disabled", A["label2"])])

    # ---- Reiter: Segment-Steuerung (innen) und Seitenleiste (links) --------
    seg_n = apple_nine(24, 24, [(0.5, 0.5, 23.5, 23.5, 8, A["card"])], 8, 120, 30)[0]
    seg_a = apple_nine(24, 24, [(0.5, 0.5, 23.5, 23.5, 8, A["fill"])], 8, 120, 30)[0]
    seg_s = apple_nine(24, 24, [(0.5, 0.5, 23.5, 23.5, 8, "#636366")], 8, 120, 30)[0]
    st.element_create("Seg.tab", "image", seg_n, ("selected", seg_s), ("active", seg_a),
                      border=8, padding=(4, 2), sticky="nswe", width=24, height=24)
    relayout("TNotebook.Tab", "Notebook.tab", "Seg.tab")
    st.configure("TNotebook", background=A["bg"], borderwidth=0, tabmargins=(2, 4, 2, 6),
                 lightcolor=A["bg"], darkcolor=A["bg"], bordercolor=A["bg"])
    st.configure("TNotebook.Tab", background=A["bg"], foreground=A["label2"],
                 padding=(14, 5), font=(F, 10), focuscolor=A["bg"])
    st.map("TNotebook.Tab", background=[], foreground=[("selected", "#FFFFFF")],
           expand=[], padding=[])
    side_n = apple_nine(28, 28, [(0, 0, 28, 28, 0, A["bg"])], 10, 160, 30)[0]
    side_a = apple_nine(28, 28, [(0.5, 0.5, 27.5, 27.5, 10, A["card"])], 10, 160, 30)[0]
    side_s = apple_nine(28, 28, [(0.5, 0.5, 27.5, 27.5, 10, A["blue"])], 10, 160, 30)[0]
    st.element_create("Side.tab", "image", side_n, ("selected", side_s), ("active", side_a),
                      border=10, padding=(4, 2), sticky="nswe", width=28, height=28)
    st.layout("Left.TNotebook.Tab", [("Side.tab", {"sticky": "nswe", "children": [
        ("Notebook.padding", {"side": "top", "sticky": "nswe", "children": [
            ("Notebook.label", {"side": "left", "sticky": "w"})]})]})])
    st.configure("Left.TNotebook", background=A["bg"], borderwidth=0, tabposition="wn",
                 tabmargins=(6, 58, 4, 8), lightcolor=A["bg"], darkcolor=A["bg"],
                 bordercolor=A["bg"])
    st.configure("Left.TNotebook.Tab", background=A["bg"], foreground=A["label"],
                 padding=(8, 8), font=(F, 11), width=10, anchor="w", compound="left")
    st.map("Left.TNotebook.Tab", foreground=[("selected", "#FFFFFF")], background=[],
           expand=[], padding=[])

    # ---- Scrollleisten: schmale, runde Griffe --------------------------------
    vth = apple_nine(10, 24, [(2, 1, 8, 23, 3, "#5A5A5E")], (0, 5, 0, 5), 0, 200)[0]
    vth_a = apple_nine(10, 24, [(1.5, 1, 8.5, 23, 3.5, "#8E8E93")], (0, 5, 0, 5), 0, 200)[0]
    hth = apple_nine(24, 10, [(1, 2, 23, 8, 3, "#5A5A5E")], (5, 0, 5, 0), 200, 0)[0]
    hth_a = apple_nine(24, 10, [(1, 1.5, 23, 8.5, 3.5, "#8E8E93")], (5, 0, 5, 0), 200, 0)[0]
    st.element_create("RV.thumb", "image", vth, ("active", vth_a), ("pressed", vth_a),
                      border=(0, 5, 0, 5), sticky="nswe", width=10, height=24)
    st.element_create("RH.thumb", "image", hth, ("active", hth_a), ("pressed", hth_a),
                      border=(5, 0, 5, 0), sticky="nswe", width=24, height=10)
    st.layout("Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
        ("RV.thumb", {"expand": "1", "sticky": "nswe"})]})])
    st.layout("Horizontal.TScrollbar", [("Horizontal.Scrollbar.trough", {"sticky": "we", "children": [
        ("RH.thumb", {"expand": "1", "sticky": "nswe"})]})])
    for sb in ("Vertical.TScrollbar", "Horizontal.TScrollbar"):
        st.configure(sb, troughcolor=A["bg"], background=A["bg"], bordercolor=A["bg"],
                     lightcolor=A["bg"], darkcolor=A["bg"], gripcount=0, arrowsize=10)

    # ---- Tabellen, Labels, Regler ---------------------------------------------
    st.configure("Treeview", background=A["card"], fieldbackground=A["card"],
                 foreground=A["label"], bordercolor=A["card"], lightcolor=A["card"],
                 darkcolor=A["card"], rowheight=30, font=(F, 10))
    st.map("Treeview", background=[("selected", A["blue"])], foreground=[("selected", "#FFFFFF")])
    st.configure("Treeview.Heading", background=A["card"], foreground=A["label2"], relief="flat",
                 font=(F, 9, "bold"), bordercolor=A["sep"], lightcolor=A["card"], darkcolor=A["card"])
    st.map("Treeview.Heading", background=[("active", A["fill"])])
    st.configure("TLabel", background=A["bg"], foreground=A["label"])
    st.configure("Dim.TLabel", background=A["bg"], foreground=A["label2"])
    st.configure("OK.TLabel", background=A["bg"], foreground=A["green"])
    st.configure("Warn.TLabel", background=A["bg"], foreground=A["orange"])
    st.configure("Bad.TLabel", background=A["bg"], foreground=A["red"])
    st.configure("Acc.TLabel", background=A["bg"], foreground=A["blue"])
    st.configure("TFrame", background=A["bg"])
    st.configure("TSeparator", background=A["sep"])
    trough = apple_nine(28, 26, [(1, 11, 27, 15, 2, A["fill2"])], (6, 0, 6, 0), 200, 0)[0]
    knob = apple_shape(26, 26, [(1, 2, 25, 26, 12, "#000000", 0.25),
                                (1, 1, 25, 25, 12, "#FFFFFF")])
    st.element_create("RS.trough", "image", trough, border=(6, 0, 6, 0), sticky="ew",
                      width=28, height=26)
    st.element_create("RS.slider", "image", knob, sticky="")
    st.layout("Horizontal.TScale", [("RS.trough", {"sticky": "ew", "children": [
        ("RS.slider", {"side": "left", "sticky": ""})]})])
    st.configure("Horizontal.TScale", background=A["bg"], troughcolor=A["bg"], sliderlength=26)
    st.configure("TProgressbar", background=A["blue"], troughcolor=A["fill"],
                 bordercolor=A["fill"], lightcolor=A["blue"], darkcolor=A["blue"])

    # ---- Widgets in Karten automatisch auf Kartenfarbe umstellen ---------
    root.bind_all("<Map>", _apple_skin_event, add="+")
    return st


_APPLE_CARD_STYLES = set()
_APPLE_TTK = ("TFrame", "TLabel", "TCheckbutton", "TRadiobutton", "TButton", "TEntry",
              "TCombobox", "TSpinbox", "TScale", "TLabelframe", "Treeview")
APPLE_TITLES = {
    "SwitchModule": ("Switch", "Cisco SG350-28P - SNMP"),
    "FritzboxModule": ("Fritz!Box", "AVM Fritz!Box - TR-064"),
    "SpeedportModule": ("Speedport", "Telekom Speedport Smart 4"),
    "ClickShareModule": ("ClickShare", "Barco ClickShare CX - REST API"),
    "StegosModule": ("Mics", "Beyerdynamic Stegos RS - CP3-Bridge"),
    "BeamerModule": ("Beamer", "Sharp XG-PH50X - LAN-Steuerung"),
    "PrinterModule": ("Drucker", "Epson WorkForce WF-7830"),
    "TouchpanelModule": ("Touchpanel", "Crestron TSW-770 - CIP-Emulation"),
    "TapoModule": ("Steckdosen", "TP-Link Tapo - KLAP"),
    "SpeedtestModule": ("Speedtest", "Internet-Geschwindigkeit - Cloudflare / Ookla"),
}


def apple_large_title(parent, cls_name):
    """iOS-Grosstitel oben auf jeder Seite (Titel fett + grauer Untertitel)."""
    title, sub = APPLE_TITLES.get(cls_name, (cls_name, ""))
    F = APPLE.get("font", "Segoe UI")
    hdr = tk.Frame(parent, bg=APPLE["bg"])
    tk.Label(hdr, text=title, bg=APPLE["bg"], fg="#FFFFFF",
             font=(F, 22, "bold"), anchor="w").pack(side="left", padx=(14, 10), pady=(10, 4))
    tk.Label(hdr, text=sub, bg=APPLE["bg"], fg=APPLE["label2"],
             font=(F, 10), anchor="w").pack(side="left", pady=(18, 4))
    return hdr
_APPLE_TK = ("Frame", "Label", "Canvas", "Checkbutton", "Radiobutton", "Scale", "Message")


def _apple_in_card(w):
    try:
        p = w.master
        while p is not None:
            c = p.winfo_class()
            if c in ("TLabelframe", "Labelframe"):
                return True
            p = p.master
    except Exception:
        pass
    return False


def _apple_skin(w):
    if getattr(w, "_apple_done", False):
        return
    try:
        w._apple_done = True
    except Exception:
        return
    try:
        cls = w.winfo_class()
    except Exception:
        return
    if cls not in _APPLE_TTK and cls not in _APPLE_TK:
        return
    if not _apple_in_card(w):
        return
    A = APPLE
    try:
        if cls in _APPLE_TTK:
            style = str(w.cget("style")) or cls
            if cls == "TScale" and style == "TScale":
                # Layout heisst Horizontal.TScale/Vertical.TScale (v1.9.3)
                style = "%s.TScale" % str(w.cget("orient")).capitalize()
            if style.startswith("Card."):
                return
            new = "Card." + style
            if new not in _APPLE_CARD_STYLES:
                st = ttk.Style(w)
                st.configure(new, background=A["card"])
                if cls == "Treeview":
                    st.configure(new, fieldbackground=A["card"])
                if cls == "TLabelframe":
                    st.configure(new + ".Label", background=A["card"])
                _APPLE_CARD_STYLES.add(new)
            w.configure(style=new)
        else:
            bg = str(w.cget("background")).lower()
            if bg in (A["bg"].lower(), "#000", "black", THEME["panel"].lower()):
                w.configure(background=A["card"])
                for opt in ("activebackground", "highlightbackground"):
                    try:
                        w.configure(**{opt: A["card"]})
                    except Exception:
                        pass
    except Exception:
        pass


def _apple_skin_event(event):
    w = event.widget
    if isinstance(w, str):
        return
    _apple_skin(w)


def apple_dark_titlebar(root):
    """Windows 10/11: dunkle Titelleiste (wie macOS-Dunkelmodus)."""
    if os.name != "nt":
        return
    try:
        import ctypes
        root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        val = ctypes.c_int(1)
        for attr in (20, 19):          # DWMWA_USE_IMMERSIVE_DARK_MODE (neu/alt)
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(val),
                                                          ctypes.sizeof(val)) == 0:
                break
        # Windows 11: abgerundete Fensterecken + Mica-Hintergrund wenn verfuegbar
        pref = ctypes.c_int(2)         # DWMWCP_ROUND
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(pref), ctypes.sizeof(pref))
    except Exception:
        pass


# ============================================================================
# ============================================================================
#  MODUL 1  -  TAPO STECKDOSEN  (KLAP-Backend + Scanner, aus TapoControl.py)
# ============================================================================
# ============================================================================
def _md5(b):    return hashlib.md5(b).digest()
def _sha1(b):   return hashlib.sha1(b).digest()
def _sha256(b): return hashlib.sha256(b).digest()


def _pack_i32(n):
    return (n % 0x100000000).to_bytes(4, "big")


def _pkcs7(data):
    p = 16 - (len(data) % 16)
    return data + bytes([p]) * p


def _unpkcs7(data):
    if not data:
        return data
    p = data[-1]
    if 1 <= p <= 16 and len(data) >= p and data[-p:] == bytes([p]) * p:
        return data[:-p]
    return data


def auth_hash_v1(user, pw):
    return _md5(_md5(user.encode()) + _md5(pw.encode()))


def auth_hash_v2(user, pw):
    return _sha256(_sha1(user.encode()) + _sha1(pw.encode()))


# ---------------------------------------------------------------------------
# v1.13.0  Tapo komplett neu
#  - eine KLAP-Sitzung je Steckdose bleibt bestehen (kein Handshake je Klick)
#  - Zugangsdaten werden OHNE zusaetzliche Anmeldeversuche geprueft: aus der
#    einen Handshake1-Antwort wird lokal verglichen, welche Zugangsdaten passen
#    (Konto 1, Konto 2, Schreibvarianten, Werkszugaenge). Erst danach folgt
#    Handshake2 mit den passenden Daten -> kein Sperren der Dose durch Raten.
#  - klare Ursachen: 403 = Drittanbieter-Kompatibilitaet aus / TPAP,
#    Hash passt nicht = andere Zugangsdaten auf der Dose, Port 80 zu = Dose
#    schlaeft (wird per UDP 20002 geweckt), keine Antwort = offline/falsche IP
#  - Diagnose je Dose: Discovery (Modell, Verschluesselung, Konto-Kennung),
#    Port, Handshake, Zugangsdaten, Geraeteinfo
# ---------------------------------------------------------------------------
TAPO_DEFAULT_CREDS = [("Tapo-Werkszugang", "test@tp-link.net", "test"),
                      ("Kasa-Werkszugang", "kasa@tp-link.net", "kasaSetup"),
                      ("leere Zugangsdaten", "", "")]
TAPO_AUTH_PAUSE = 45          # s: nach Zugangsdaten-Fehler nicht sofort erneut anmelden


class TapoError(Exception):
    """kind: net, sleep, 403, auth, proto, session, dev"""

    def __init__(self, msg, kind="proto"):
        Exception.__init__(self, msg)
        self.kind = kind


def tapo_hostport(ip):
    ip = addr_clean(ip)
    if ip.count(":") == 1:
        h, p = ip.split(":")
        try:
            return h, int(p)
        except Exception:
            return h, 80
    return ip, 80


def _tapo_net_text(exc):
    s = str(exc)
    low = s.lower()
    if "timed out" in low or "timeout" in low:
        return "keine Antwort (Dose aus, falsche IP oder anderes Netz)"
    if "refused" in low or "10061" in s:
        return "Port 80 geschlossen (Dose schlaeft oder kein Tapo-Geraet)"
    if "unreachable" in low or "no route" in low or "10065" in s or "10051" in s:
        return "Netz nicht erreichbar"
    return _short(s)


# ---- Discovery (UDP 20002) -------------------------------------------------
_TAPO_RSA = [None]


def _tapo_disco_query():
    """Discovery-Paket wie die Tapo-App (mit RSA-Schluessel, falls moeglich)."""
    import zlib as _z
    payload = b""
    try:
        if _TAPO_RSA[0] is None:
            from cryptography.hazmat.primitives.asymmetric import rsa
            from cryptography.hazmat.primitives import serialization
            k = rsa.generate_private_key(public_exponent=65537, key_size=1024)
            _TAPO_RSA[0] = k.public_key().public_bytes(
                serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo).decode()
        payload = json.dumps({"params": {"rsa_key": _TAPO_RSA[0]}}).encode()
    except Exception:
        payload = b""
    if not payload:
        return bytes.fromhex("020000010000000000000000463cb5d3")
    serial = int.from_bytes(os.urandom(4), "big")
    hdr = struct.pack(">BBHHBBII", 2, 0, 1, len(payload), 17, 0, serial, 0x5A6B7C8D)
    q = bytearray(hdr + payload)
    q[12:16] = (_z.crc32(bytes(q)) & 0xFFFFFFFF).to_bytes(4, "big")
    return bytes(q)


_DISCOVERY_QUERY_20002 = bytes.fromhex("020000010000000000000000463cb5d3")
_DISCOVERY_PORTS = (20002, 20004)


def _parse_discovery(data, src_ip):
    try:
        if not data or len(data) <= 16:
            return None
        obj = json.loads(data[16:].decode("utf-8", "ignore"))
    except Exception:
        return None
    res = obj.get("result", obj) if isinstance(obj, dict) else {}
    if not isinstance(res, dict):
        return None
    dtype = str(res.get("device_type", "") or "")
    model = str(res.get("device_model", "") or res.get("model", "") or "").split("(")[0].strip()
    if not dtype and not model:
        return None
    sch = res.get("mgt_encrypt_schm") or {}
    enc = str(sch.get("encrypt_type", "") or "")
    if res.get("tpap") and not enc:
        enc = "TPAP"
    return {"ip": str(res.get("ip", "") or src_ip), "type": dtype, "model": model,
            "mac": str(res.get("mac", "") or ""), "owner": str(res.get("owner", "") or ""),
            "factory": bool(res.get("factory_default")), "enc": enc,
            "port": sch.get("http_port") or 80, "https": bool(sch.get("is_support_https")),
            "tpap": bool(res.get("tpap"))}


def tapo_discover_one(ip, timeout=1.5):
    """Einzelne Dose per UDP 20002 fragen (weckt auch ihren Webserver)."""
    host = tapo_hostport(ip)[0]
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.3)
    except Exception:
        return None
    try:
        end = time.time() + timeout
        for q in (_tapo_disco_query(), _DISCOVERY_QUERY_20002):
            try:
                s.sendto(q, (host, 20002))
            except OSError:
                pass
        while time.time() < end:
            try:
                data, addr = s.recvfrom(8192)
            except socket.timeout:
                continue
            except OSError:
                break
            if addr[0] == host:
                info = _parse_discovery(data, host)
                if info:
                    return info
        return None
    finally:
        try:
            s.close()
        except Exception:
            pass


def local_ipv4s():
    ips = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127."):
                ips.add(ip)
    except Exception:
        pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ips.add(s.getsockname()[0])
        s.close()
    except Exception:
        pass
    return sorted(ips)


def subnets_from_ips(ips):
    subs = []
    for ip in ips:
        parts = ip.split(".")
        if len(parts) == 4:
            base = ".".join(parts[:3]) + "."
            if base not in subs:
                subs.append(base)
    return subs


def broadcast_targets():
    tgts = ["255.255.255.255"] + [b + "255" for b in subnets_from_ips(local_ipv4s())]
    out = []
    for t in tgts:
        if t not in out:
            out.append(t)
    return out


def discover_broadcast(timeout=4.0, packets=3, on_found=None, stop_flag=None):
    found = {}
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        s.settimeout(0.4)
        s.bind(("", 0))
    except Exception:
        return found
    tgts = broadcast_targets()
    qs = (_tapo_disco_query(), _DISCOVERY_QUERY_20002)

    def send_all():
        for tgt in tgts:
            for port in _DISCOVERY_PORTS:
                for q in qs:
                    try:
                        s.sendto(q, (tgt, port))
                    except OSError:
                        pass
    send_all()
    sent, step = 1, max(0.5, timeout / max(1, packets))
    next_send = time.time() + step
    end = time.time() + timeout
    while time.time() < end:
        if stop_flag and stop_flag():
            break
        if sent < packets and time.time() >= next_send:
            send_all()
            sent += 1
            next_send = time.time() + step
        try:
            data, addr = s.recvfrom(8192)
        except socket.timeout:
            continue
        except Exception:
            break
        if addr[0] in found:
            continue
        info = _parse_discovery(data, addr[0])
        if info:
            found[addr[0]] = info
            if on_found:
                on_found(addr[0], info)
    try:
        s.close()
    except Exception:
        pass
    return found


_TYPE_LABELS = {
    "SMART.TAPOPLUG": "Steckdose", "SMART.TAPOBULB": "Lampe", "SMART.TAPOSWITCH": "Schalter",
    "SMART.TAPOHUB": "Hub", "SMART.TAPOSENSOR": "Sensor", "SMART.IPCAMERA": "Kamera",
    "SMART.TAPODOORBELL": "Tuerklingel", "SMART.TAPOROBOVAC": "Staubsauger", "SMART.TAPOCHIME": "Gong",
    "SMART.KASAPLUG": "Kasa-Steckdose", "SMART.KASASWITCH": "Kasa-Schalter", "SMART.KASAHUB": "Kasa-Hub",
    "IOT.SMARTPLUGSWITCH": "Steckdose (IOT)", "IOT.SMARTBULB": "Lampe (IOT)", "IOT.IPCAMERA": "Kamera (IOT)",
}


def _type_label(dtype, model):
    lab = _TYPE_LABELS.get((dtype or "").upper())
    if lab and model:
        return "%s %s" % (lab, model)
    return lab or model or dtype or "Tapo-Geraet"


def _tcp_open(ip, port=80, timeout=0.6):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        r = s.connect_ex((ip, port))
        s.close()
        return r == 0
    except Exception:
        return False


# ---- KLAP-Sitzung ------------------------------------------------------------
class KlapSession(object):
    def __init__(self, ip, timeout=5, log=None):
        self.host, self.port = tapo_hostport(ip)
        self.ip = ip
        self.timeout = timeout
        self._log = log or (lambda s: None)
        self.lock = threading.RLock()
        self.ready = False
        self.expires = 0.0
        self.matched = ""
        self.variant = ""
        self._http = None
        self._jar = None
        self._opener = None

    def log(self, s):
        self._log("%s: %s" % (self.host, s))

    def _url(self, path):
        return "http://%s%s%s" % (self.host, "" if self.port == 80 else ":%d" % self.port, path)

    def _new_http(self):
        if requests is not None:
            if self._http is not None:
                try:
                    self._http.close()
                except Exception:
                    pass
            self._http = requests.Session()
            self._http.trust_env = False            # nie ueber einen Proxy ins eigene Netz
        else:
            import urllib.request
            import http.cookiejar
            self._jar = http.cookiejar.CookieJar()
            self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}),
                                                       urllib.request.HTTPCookieProcessor(self._jar))

    def _post(self, path, body):
        hdr = {"Content-Type": "application/octet-stream", "Accept": "*/*"}
        try:
            if requests is not None:
                r = self._http.post(self._url(path), data=body, timeout=self.timeout, headers=hdr)
                return r.status_code, r.headers, r.content
            import urllib.request
            import urllib.error
            req = urllib.request.Request(self._url(path), data=body, method="POST", headers=hdr)
            try:
                with self._opener.open(req, timeout=self.timeout) as r:
                    return r.status, dict(r.headers), r.read()
            except urllib.error.HTTPError as e:
                return e.code, dict(e.headers or {}), e.read() or b""
        except Exception as exc:
            raise TapoError(_tapo_net_text(exc), "net")

    @staticmethod
    def _cookie_timeout(headers):
        try:
            ck = headers.get("Set-Cookie") or headers.get("set-cookie") or ""
            m = re.search(r"TIMEOUT=(\d+)", ck)
            return int(m.group(1)) if m else 86400
        except Exception:
            return 86400

    def handshake(self, candidates):
        """candidates: [(bezeichnung, email, passwort)] - es wird nur EINMAL angemeldet."""
        with self.lock:
            self.ready = False
            self._new_http()
            ls = os.urandom(16)
            st, h, body = self._post("/app/handshake1", ls)
            if st == 403:
                raise TapoError("Dose verweigert die lokale Anmeldung (HTTP 403). In der Tapo-App unter "
                                "Ich > Drittanbieter-Dienste die 'Drittanbieter-Kompatibilit\u00e4t' einschalten, "
                                "1 Minute warten, dann erneut versuchen.", "403")
            if st == 404:
                raise TapoError("Dose kennt die KLAP-Anmeldung nicht (HTTP 404) - sehr alte Firmware oder "
                                "kein Tapo-Ger\u00e4t.", "proto")
            if st != 200 or len(body) < 48:
                raise TapoError("Handshake1: unerwartete Antwort (HTTP %s, %d Byte)" % (st, len(body)), "proto")
            rs, server_hash = body[:16], body[16:48]
            seen = set()
            hit = None
            for label, u, p in candidates:
                if (u, p) in seen:
                    continue
                seen.add((u, p))
                a1 = auth_hash_v1(u, p)
                if _sha256(ls + a1) == server_hash:
                    hit = (label, a1, 1)
                    break
                a2 = auth_hash_v2(u, p)
                if _sha256(ls + rs + a2) == server_hash:
                    hit = (label, a2, 2)
                    break
            if hit is None:
                raise TapoError("Zugangsdaten passen nicht zu dieser Dose (gepr\u00fcft: %s)."
                                % ", ".join(c[0] for c in candidates), "auth")
            label, ah, ver = hit
            hs2 = _sha256(rs + ah) if ver == 1 else _sha256(rs + ls + ah)
            st2, _h2, _b2 = self._post("/app/handshake2", hs2)
            if st2 == 403:
                raise TapoError("Handshake2 abgewiesen (HTTP 403) - Drittanbieter-Kompatibilit\u00e4t in der "
                                "Tapo-App pr\u00fcfen.", "403")
            if st2 != 200:
                raise TapoError("Handshake2: HTTP %s" % st2, "proto")
            self.key = _sha256(b"lsk" + ls + rs + ah)[:16]
            fiv = _sha256(b"iv" + ls + rs + ah)
            self.iv12 = fiv[:12]
            self.seq = int.from_bytes(fiv[-4:], "big", signed=True)
            self.sig28 = _sha256(b"ldk" + ls + rs + ah)[:28]
            self.expires = time.time() + max(60, self._cookie_timeout(h) - 120)
            self.matched, self.variant = label, "v%d" % ver
            self.ready = True
            return label

    def request(self, method, params=None):
        with self.lock:
            if not self.ready or time.time() > self.expires:
                self.ready = False
                raise TapoError("Sitzung abgelaufen", "session")
            obj = {"method": method}
            if params is not None:
                obj["params"] = params
            self.seq += 1
            seq = self.seq
            iv = self.iv12 + _pack_i32(seq)
            ct = AES.new(self.key, AES.MODE_CBC, iv).encrypt(_pkcs7(json.dumps(obj).encode()))
            sig = _sha256(self.sig28 + _pack_i32(seq) + ct)
            st, _h, body = self._post("/app/request?seq=%d" % seq, sig + ct)
            if st != 200:
                self.ready = False
                raise TapoError("Sitzung beendet (HTTP %s)" % st, "session")
            if len(body) <= 32:
                self.ready = False
                raise TapoError("leere Antwort", "session")
            plain = _unpkcs7(AES.new(self.key, AES.MODE_CBC, iv).decrypt(body[32:]))
            try:
                res = json.loads(plain.decode("utf-8"))
            except Exception:
                self.ready = False
                raise TapoError("Antwort nicht lesbar (Sitzung neu)", "session")
            ec = res.get("error_code", 0) if isinstance(res, dict) else 0
            if ec in (-1012, -1501, 9999, 1002):
                self.ready = False
                raise TapoError("Sitzung von der Dose beendet (Code %s)" % ec, "session")
            if ec not in (0, None):
                raise TapoError("Dose meldet Fehler %s bei %s" % (ec, method), "dev")
            return res.get("result", {}) if isinstance(res, dict) else {}


def tapo_candidates(acc1, acc2=None, which="auto"):
    """Kandidaten-Liste aus Konto 1/2 inkl. Schreibvarianten und Werkszugaengen."""
    out = []

    def add(name, acc):
        if not acc:
            return
        u, p = acc
        if not (u or p):
            return
        out.append((name, u, p))
        us, ps = u.strip(), p.strip()
        if (us, ps) != (u, p):
            out.append((name + " (ohne Leerzeichen)", us, ps))
        if us.lower() != us:
            out.append((name + " (E-Mail klein)", us.lower(), ps))
    if which in ("auto", "1"):
        add("Konto 1", acc1)
    if which in ("auto", "2"):
        add("Konto 2", acc2)
    out += TAPO_DEFAULT_CREDS
    return out


class TapoPlug(object):
    """Eine Steckdose: haelt die Sitzung und meldet sich bei Bedarf neu an."""

    def __init__(self, ip, log=None):
        self.ip = ip
        self.log = log or (lambda s: None)
        self.sess = KlapSession(ip, log=log)
        self.auth_block_until = 0.0
        self.auth_error = None
        self.disco = None

    def connect(self, cands, force=False):
        if self.sess.ready and time.time() < self.sess.expires and not force:
            return self.sess.matched
        if time.time() < self.auth_block_until and not force:
            raise self.auth_error
        host, port = tapo_hostport(self.ip)
        if not _tcp_open(host, port, 1.0):
            # Webserver der Dose schlaeft (Firmware 1.4.x) -> per UDP wecken
            self.disco = tapo_discover_one(self.ip) or self.disco
            time.sleep(0.8)
            if not _tcp_open(host, port, 2.0):
                if self.disco:
                    raise TapoError("Dose antwortet auf die Suche (UDP), aber Port %d bleibt zu%s."
                                    % (port, (" - sie meldet Verschl\u00fcsselung %s" % self.disco["enc"])
                                              if self.disco.get("enc") else ""), "sleep")
                raise TapoError("keine Antwort (Dose aus, falsche IP oder anderes Netz)", "net")
        try:
            lab = self.sess.handshake(cands)
        except TapoError as e:
            if e.kind in ("auth", "403"):
                self.auth_block_until = time.time() + TAPO_AUTH_PAUSE
                self.auth_error = e
            raise
        self.auth_error = None
        if lab != "Konto 1" and lab != "Konto 2":
            self.log("%s: angemeldet mit %s" % (tapo_hostport(self.ip)[0], lab))
        return lab

    def call(self, cands, method, params=None):
        self.connect(cands)
        try:
            return self.sess.request(method, params)
        except TapoError as e:
            if e.kind != "session":
                raise
            self.connect(cands, force=True)
            return self.sess.request(method, params)


def tapo_decode_name(v):
    import base64 as _b64
    try:
        return _b64.b64decode(v).decode("utf-8")
    except Exception:
        return str(v or "")


def tapo_self_test():
    user = "test@example.com"
    pw = "password123"
    ls = bytes(range(0, 16))
    rs = bytes(range(16, 32))
    ah1 = auth_hash_v1(user, pw)
    key = _sha256(b"lsk" + ls + rs + ah1)[:16]
    fiv = _sha256(b"iv" + ls + rs + ah1)
    iv12 = fiv[:12]
    seq0 = int.from_bytes(fiv[-4:], "big", signed=True)
    iv = iv12 + _pack_i32(seq0 + 1)
    ct = AES.new(key, AES.MODE_CBC, iv).encrypt(_pkcs7(b'{"method":"get_device_info"}'))
    checks = [
        ("authV1", ah1.hex(), "ed4b544f34946056acefca011ac50d14"),
        ("authV2", auth_hash_v2(user, pw).hex(),
         "03b89b057ab6230fa1b27cb6bfba70562d962299cd9611b3050786c864cf1574"),
        ("hs1_v1", _sha256(ls + ah1).hex(), "b5a01f3f0a25cd914adf2db490a5562540d0df9a848410f96617ffcb0e9f33c2"),
        ("key", key.hex(), "0f8d3ecb6a96730cb1e279c0b6538d52"),
        ("seq0", str(seq0), "1880804569"),
        ("cipher", ct.hex(), "571e1914496c47178a063b09e6f5f914975a70e778639abece123673322c6910"),
    ]
    ok_all = all(g == w for _n, g, w in checks)
    lines = ["%-8s %s" % (n, "OK" if g == w else ("FAIL got=" + g)) for n, g, w in checks]
    return ok_all, "Selbsttest %s\n%s" % ("PASS" if ok_all else "FAIL", "\n".join(lines))


def scan_network(subnets, progress=None, found_cb=None, stop_flag=None, host_range=range(1, 255), workers=64):
    """Port-80-Sweep: jede Adresse, die auf /app/handshake1 wie eine Tapo-Dose antwortet."""
    targets = [b + str(h) for b in subnets for h in host_range]
    total = len(targets)
    done = [0]
    lock = threading.Lock()
    q = queue.Queue()
    for t in targets:
        q.put(t)

    def probe(ip):
        try:
            if requests is not None:
                s = requests.Session()
                s.trust_env = False
                r = s.post("http://%s/app/handshake1" % ip, data=os.urandom(16), timeout=1.5,
                           headers={"Content-Type": "application/octet-stream"})
                return r.status_code == 403 or (r.status_code == 200 and len(r.content) >= 48)
            ks = KlapSession(ip, timeout=1.5)
            ks._new_http()
            st, _h, b = ks._post("/app/handshake1", os.urandom(16))
            return st == 403 or (st == 200 and len(b) >= 48)
        except Exception:
            return False

    def worker():
        while True:
            if stop_flag and stop_flag():
                return
            try:
                ip = q.get_nowait()
            except queue.Empty:
                return
            hit = _tcp_open(ip, 80, 0.35) and probe(ip)
            with lock:
                done[0] += 1
                d = done[0]
            if hit and found_cb:
                found_cb(ip)
            if progress:
                progress(d, total)

    th = [threading.Thread(target=worker, daemon=True) for _ in range(workers)]
    for t in th:
        t.start()
    for t in th:
        t.join()


class TapoModule(ttk.Frame):
    """Layer: Tapo-Steckdosen (v1.13.0 neu): Sitzung je Dose, 2 Konten, Diagnose."""
    NPLUGS = 20

    def __init__(self, parent):
        super().__init__(parent)
        self.CFG = os.path.join(_base_dir(), "tapo_config.json")
        self.ui_q = queue.Queue()
        self.rows = []
        self.plugs = {}                 # ip -> TapoPlug
        self._busy = set()
        self._scan = {"running": False, "stop": False}
        self._auto_job = None
        self._build()
        self._load_cfg()
        self.log("Steckdosen bereit. Verschl\u00fcsselung: %s, HTTP: %s"
                 % (TAPO_CRYPTO, "requests" if requests is not None else "urllib (eingebaut)"))
        ok, txt = tapo_self_test()
        self.log("Krypto-Selbsttest: %s" % ("OK" if ok else txt))
        self._pump()
        self.after(1500, self._auto_tick)

    # ---- UI-Grundlagen
    def _pump(self):
        while True:
            try:
                fn = self.ui_q.get_nowait()
            except queue.Empty:
                break
            try:
                fn()
            except Exception as exc:
                print("[UI] Tapo: %s" % exc)
        self.after(60, self._pump)

    def ui_call(self, fn):
        self.ui_q.put(fn)

    def log(self, s):
        line = time.strftime("%H:%M:%S ") + s
        self.ui_call(lambda: (self.log_txt.insert("end", line + "\n"), self.log_txt.see("end")))

    def _build(self):
        top = ttk.LabelFrame(self, text="Tapo-Konten (genau wie in der Tapo-App, Gro\u00df/Klein beachten)")
        top.pack(fill="x", padx=8, pady=6)
        self.email_var, self.pass_var = tk.StringVar(), tk.StringVar()
        self.email2_var, self.pass2_var = tk.StringVar(), tk.StringVar()
        for r, (lab, ev, pv) in enumerate((("Konto 1", self.email_var, self.pass_var),
                                            ("Konto 2 (optional)", self.email2_var, self.pass2_var))):
            ttk.Label(top, text=lab).grid(row=r, column=0, sticky="w", padx=6, pady=3)
            ttk.Label(top, text="E-Mail").grid(row=r, column=1, sticky="e", padx=4)
            ttk.Entry(top, textvariable=ev, width=28).grid(row=r, column=2, padx=4, pady=3)
            ttk.Label(top, text="Passwort").grid(row=r, column=3, sticky="e", padx=4)
            ttk.Entry(top, textvariable=pv, width=16, show="*").grid(row=r, column=4, padx=4, pady=3)
        opt = ttk.Frame(top)
        opt.grid(row=2, column=0, columnspan=5, sticky="w", padx=4, pady=(2, 4))
        self.save_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(opt, text="Passw\u00f6rter speichern", variable=self.save_var).pack(side="left", padx=4)
        self.auto_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(opt, text="alle 15 s automatisch abfragen", variable=self.auto_var).pack(side="left", padx=12)
        for v in (self.email_var, self.pass_var, self.email2_var, self.pass2_var):
            v.trace_add("write", lambda *_a: self._creds_changed())

        outer = ttk.LabelFrame(self, text="Steckdosen")
        outer.pack(fill="both", expand=False, padx=8, pady=6)
        canvas = tk.Canvas(outer, height=300, highlightthickness=0)
        vbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        hbar = ttk.Scrollbar(outer, orient="horizontal", command=canvas.xview)
        canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)
        vbar.pack(side="right", fill="y")
        hbar.pack(side="bottom", fill="x")
        canvas.pack(side="left", fill="both", expand=True)
        mid = ttk.Frame(canvas)
        win_id = canvas.create_window((0, 0), window=mid, anchor="nw")

        def _tsync(_e=None):
            try:
                canvas.itemconfig(win_id, width=max(canvas.winfo_width(), mid.winfo_reqwidth()))
                canvas.configure(scrollregion=canvas.bbox("all"))
            except Exception:
                pass
        mid.bind("<Configure>", _tsync)
        canvas.bind("<Configure>", _tsync)
        for c, h in enumerate(["", "Name", "IP-Adresse", "Konto", "Zustand"]):
            ttk.Label(mid, text=h, font=(APPLE.get("font", "Segoe UI"), 9, "bold")).grid(
                row=0, column=c, padx=4, pady=2, sticky="w")
        for i in range(self.NPLUGS):
            led_cv = tk.Canvas(mid, width=18, height=18, highlightthickness=0)
            led_id = led_cv.create_oval(3, 3, 15, 15, fill="#636366", outline="")
            led_cv.grid(row=2 * i + 1, column=0, padx=(6, 2))
            name_var, ip_var = tk.StringVar(), tk.StringVar()
            acc_var = tk.StringVar(value="Auto")
            status_var, info_var = tk.StringVar(value="-"), tk.StringVar(value="")
            ttk.Entry(mid, textvariable=name_var, width=11).grid(row=2 * i + 1, column=1, padx=3, pady=2)
            e_ip = ttk.Entry(mid, textvariable=ip_var, width=13)
            e_ip.grid(row=2 * i + 1, column=2, padx=3, pady=2)
            watch_addr(self, [e_ip], (lambda idx=i: self.addr_reload_row(idx)), name="Steckdose %d" % (i + 1))
            cb = ttk.Combobox(mid, textvariable=acc_var, values=("Auto", "Konto 1", "Konto 2"),
                              width=7, state="readonly")
            cb.grid(row=2 * i + 1, column=3, padx=3)
            cb.bind("<<ComboboxSelected>>", lambda e, idx=i: self._acc_changed(idx))
            st_lbl = ttk.Label(mid, textvariable=status_var, width=15)
            st_lbl.grid(row=2 * i + 1, column=4, padx=3, sticky="w")
            ttk.Button(mid, text="Ein", width=4, command=lambda idx=i: self.action(idx, "on")).grid(row=2 * i + 1, column=5, padx=2)
            ttk.Button(mid, text="Aus", width=4, command=lambda idx=i: self.action(idx, "off")).grid(row=2 * i + 1, column=6, padx=2)
            ttk.Button(mid, text="Info", width=4, command=lambda idx=i: self.action(idx, "info")).grid(row=2 * i + 1, column=7, padx=2)
            ttk.Button(mid, text="Diagnose", width=8, command=lambda idx=i: self.diagnose(idx)).grid(row=2 * i + 1, column=8, padx=2)
            ttk.Label(mid, textvariable=info_var, foreground=APPLE["label2"], wraplength=620, justify="left",
                      font=(APPLE.get("font", "Segoe UI"), 8)).grid(row=2 * i + 2, column=1, columnspan=8,
                                                                     padx=4, pady=(0, 6), sticky="w")
            self.rows.append(dict(name=name_var, ip=ip_var, acc=acc_var, status=status_var, info=info_var,
                                  led_cv=led_cv, led_id=led_id, st_lbl=st_lbl))

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=8, pady=2)
        ttk.Button(bar, text="Ger\u00e4te suchen", style="Accent.TButton", command=self.start_scan).pack(side="left", padx=4)
        ttk.Button(bar, text="Alle abfragen", command=lambda: self.all_rows("info")).pack(side="left", padx=4)
        ttk.Button(bar, text="Alle ein", command=lambda: self.all_rows("on", True)).pack(side="left", padx=4)
        ttk.Button(bar, text="Alle aus", style="Danger.TButton", command=lambda: self.all_rows("off", True)).pack(side="left", padx=4)
        ttk.Button(bar, text="Diagnose alle", command=self.diagnose_all).pack(side="left", padx=4)
        ttk.Button(bar, text="Log leeren", command=lambda: self.log_txt.delete("1.0", "end")).pack(side="left", padx=4)
        self.scan_status = tk.StringVar(value="")
        ttk.Label(bar, textvariable=self.scan_status).pack(side="left", padx=8)

        lf = ttk.LabelFrame(self, text="Protokoll")
        lf.pack(fill="both", expand=True, padx=8, pady=6)
        self.log_txt = tk.Text(lf, height=12, wrap="word", font=("Consolas", 9))
        self.log_txt.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(lf, command=self.log_txt.yview)
        sb.pack(side="right", fill="y")
        self.log_txt.config(yscrollcommand=sb.set)

    # ---- Anzeige
    def _show(self, idx, color=None, status=None, info=None):
        r = self.rows[idx]

        def do():
            if color is not None:
                r["led_cv"].itemconfig(r["led_id"], fill=color)
                r["st_lbl"].configure(foreground=color if color not in ("#636366",) else APPLE["label2"])
            if status is not None:
                r["status"].set(status)
            if info is not None:
                r["info"].set(info)
        self.ui_call(do)

    @staticmethod
    def looks_like_ip(s):
        return bool(_IPV4_RE.match(tapo_hostport(s)[0])) and addr_valid(tapo_hostport(s)[0])

    def _cands(self, idx):
        which = {"Konto 1": "1", "Konto 2": "2"}.get(self.rows[idx]["acc"].get(), "auto")
        return tapo_candidates((self.email_var.get(), self.pass_var.get()),
                               (self.email2_var.get(), self.pass2_var.get()), which)

    def _plug(self, ip):
        p = self.plugs.get(ip)
        if p is None:
            p = TapoPlug(ip, log=self.log)
            self.plugs[ip] = p
        return p

    def _creds_changed(self):
        for p in self.plugs.values():
            p.auth_block_until = 0.0
            p.sess.ready = False

    def _acc_changed(self, idx):
        ip = addr_clean(self.rows[idx]["ip"].get())
        if ip in self.plugs:
            self.plugs[ip].auth_block_until = 0.0
            self.plugs[ip].sess.ready = False
        self.save_cfg()
        self.action(idx, "info")

    def _explain(self, e):
        if e.kind == "auth":
            return ("Zugang falsch", "Zugangsdaten passen nicht - 'Diagnose' dr\u00fccken, Erkl\u00e4rung im Protokoll.")
        if e.kind == "403":
            return ("gesperrt (403)", "Drittanbieter-Kompatibilit\u00e4t in der Tapo-App einschalten - Erkl\u00e4rung im Protokoll.")
        if e.kind in ("net", "sleep"):
            return ("offline", str(e))
        return ("Fehler", str(e))

    def _explain_long(self, e):
        if e.kind == "auth":
            return ("andere Zugangsdaten", "Diese Dose hat andere Zugangsdaten gespeichert als eingetragen. "
                    "Pr\u00fcfen: E-Mail und Passwort Zeichen f\u00fcr Zeichen wie in der Tapo-App; geh\u00f6rt die "
                    "Dose zu einem anderen Konto, dieses als Konto 2 eintragen. Hilft das nicht: Dose in der Tapo-App "
                    "entfernen, zur\u00fccksetzen (Knopf 5 s) und neu hinzuf\u00fcgen.")
        if e.kind == "403":
            return ("gesperrt (403)", str(e))
        if e.kind in ("net", "sleep"):
            return ("offline", str(e))
        return ("Fehler", str(e))

    # ---- Aktionen
    def action(self, idx, what):
        ip = addr_clean(self.rows[idx]["ip"].get())
        if not ip:
            return
        if not self.looks_like_ip(ip):
            self._show(idx, APPLE["red"], "keine IP", "Bitte im IP-Feld die Adresse eintragen (z.B. 192.168.0.130).")
            return
        key = (idx, what)
        if key in self._busy:
            return
        self._busy.add(key)
        self._show(idx, APPLE["orange"], "\u2026")
        cands = self._cands(idx)

        def work():
            try:
                plug = self._plug(ip)
                if what in ("on", "off"):
                    plug.call(cands, "set_device_info", {"device_on": what == "on"})
                    self.log("%s: geschaltet -> %s" % (ip, "EIN" if what == "on" else "AUS"))
                res = plug.call(cands, "get_device_info")
                on = res.get("device_on") is True
                nick = tapo_decode_name(res.get("nickname", ""))
                parts = [res.get("model", ""), "FW " + str(res.get("fw_ver", "")).split(" ")[0]]
                if res.get("rssi") is not None:
                    parts.append("WLAN %s dBm" % res.get("rssi"))
                if res.get("on_time"):
                    parts.append("an seit %s" % self._dur(res.get("on_time")))
                if plug.sess.matched not in ("Konto 1", "Konto 2"):
                    parts.append("Zugang: %s" % plug.sess.matched)
                elif self.rows[idx]["acc"].get() == "Auto":
                    parts.append(plug.sess.matched)
                if res.get("overheated"):
                    parts.append("\u00dcBERHITZT")
                if str(res.get("model", "")).upper().startswith(("P110", "P115", "KP125")):
                    try:
                        en = plug.call(cands, "get_energy_usage")
                        w = en.get("current_power")
                        if w is not None:
                            parts.append("%.1f W" % (w / 1000.0))
                        if en.get("today_energy") is not None:
                            parts.append("heute %.2f kWh" % (en["today_energy"] / 1000.0))
                    except TapoError:
                        pass
                info = "  \u00b7  ".join(p for p in parts if p)

                def fill(n=nick):
                    if n and not self.rows[idx]["name"].get().strip():
                        self.rows[idx]["name"].set(n)
                self.ui_call(fill)
                self._show(idx, APPLE["green"] if on else APPLE["gray"], "EIN" if on else "AUS", info)
                if what == "info" and getattr(plug, "_last_log", None) != (on, plug.sess.matched):
                    self.log("%s: %s, %s (%s)" % (ip, nick or "Dose", "EIN" if on else "AUS", plug.sess.matched))
                plug._last_log = (on, plug.sess.matched)
            except TapoError as e:
                st, txt = self._explain(e)
                self._show(idx, APPLE["red"] if e.kind != "net" else "#636366", st, txt)
                plug = self.plugs.get(ip)
                if getattr(plug, "_last_err", None) != str(e):
                    self.log("%s: %s - %s" % (ip, st, e))
                    if e.kind == "auth":
                        self.log("   -> " + self._explain_long(e)[1])
                if plug is not None:
                    plug._last_err = str(e)
                    plug._last_log = None
            except Exception as e:
                self._show(idx, APPLE["red"], "Fehler", _short(e))
                self.log("%s: FEHLER - %s" % (ip, _short(e)))
            finally:
                self._busy.discard(key)
        threading.Thread(target=work, daemon=True).start()

    @staticmethod
    def _dur(sec):
        try:
            sec = int(sec)
        except Exception:
            return str(sec)
        d, r = divmod(sec, 86400)
        h, r = divmod(r, 3600)
        m = r // 60
        return ("%dd %dh" % (d, h)) if d else ("%dh %dmin" % (h, m) if h else "%d min" % m)

    def all_rows(self, what, confirm=False):
        idxs = [i for i in range(self.NPLUGS) if self.rows[i]["ip"].get().strip()]
        if not idxs:
            return
        if confirm and not messagebox.askyesno(APP_NAME, "Alle %d Steckdosen %sschalten?"
                                               % (len(idxs), "ein" if what == "on" else "aus")):
            return
        for i in idxs:
            self.action(i, what)

    def _auto_tick(self):
        try:
            if self.auto_var.get() and self.winfo_ismapped():
                for i in range(self.NPLUGS):
                    if self.rows[i]["ip"].get().strip():
                        self.action(i, "info")
        except Exception:
            pass
        self._auto_job = self.after(15000, self._auto_tick)

    # ---- Diagnose
    def diagnose(self, idx, summary=None):
        ip = addr_clean(self.rows[idx]["ip"].get())
        if not ip:
            return
        cands = self._cands(idx)
        name = self.rows[idx]["name"].get().strip() or ip

        def work():
            L = ["--- Diagnose %s (%s) ---" % (name, ip)]
            host, port = tapo_hostport(ip)
            d = tapo_discover_one(ip, 2.0)
            if d:
                L.append("1 Suche (UDP 20002): %s, Verschl\u00fcsselung %s, Werkszustand %s, Konto-Kennung %s"
                         % (_type_label(d["type"], d["model"]), d["enc"] or "?", "ja" if d["factory"] else "nein",
                            (d["owner"][:8] + "...") if d["owner"] else "-"))
                if d["enc"].upper() == "TPAP" or d["tpap"]:
                    L.append("  -> Dose meldet das neue TPAP-Verfahren: in der Tapo-App 'Drittanbieter-"
                             "Kompatibilit\u00e4t' einschalten, dann spricht sie wieder KLAP.")
            else:
                L.append("1 Suche (UDP 20002): keine Antwort (Firewall/WLAN-Isolation oder Dose aus)")
            if summary is not None:
                summary.append((ip, d))
            p80 = _tcp_open(host, port, 1.5)
            L.append("2 Port %d: %s" % (port, "offen" if p80 else "zu / keine Antwort"))
            plug = self._plug(ip)
            plug.auth_block_until = 0.0
            try:
                lab = plug.connect(cands, force=True)
                L.append("3 Anmeldung: OK mit %s (KLAP %s)" % (lab, plug.sess.variant))
                res = plug.sess.request("get_device_info")
                L.append("4 Ger\u00e4t: %s '%s', HW %s, FW %s, %s, WLAN %s dBm"
                         % (res.get("model"), tapo_decode_name(res.get("nickname", "")), res.get("hw_ver"),
                            res.get("fw_ver"), "EIN" if res.get("device_on") else "AUS", res.get("rssi")))
            except TapoError as e:
                st, txt = self._explain(e)
                L.append("3 Anmeldung: %s - %s" % (st, e))
                if e.kind == "auth":
                    L.append("  -> " + self._explain_long(e)[1])
            for ln in L:
                self.log(ln)
        threading.Thread(target=work, daemon=True).start()

    def diagnose_all(self):
        idxs = [i for i in range(self.NPLUGS) if self.rows[i]["ip"].get().strip()]
        summary = []
        for i in idxs:
            self.diagnose(i, summary)

        def report(tries=0):
            if len(summary) < len(idxs) and tries < 40:
                self.after(500, lambda: report(tries + 1))
                return
            owners = {}
            for ip, d in summary:
                if d and d.get("owner"):
                    owners.setdefault(d["owner"], []).append(ip)
            if len(owners) > 1:
                self.log("HINWEIS: Die Dosen geh\u00f6ren zu %d verschiedenen Tapo-Konten: %s"
                         % (len(owners), " | ".join(", ".join(v) for v in owners.values())))
            elif owners:
                self.log("Alle antwortenden Dosen geh\u00f6ren zum selben Tapo-Konto.")
        self.after(2500, report)

    # ---- Suche
    def current_ips_in_rows(self):
        return set(addr_clean(r["ip"].get()) for r in self.rows if r["ip"].get().strip())

    def adopt_ip(self, ip, label=None):
        if ip in self.current_ips_in_rows():
            return
        for i, r in enumerate(self.rows):
            if not r["ip"].get().strip():
                r["ip"].set(ip)
                if not r["name"].get().strip():
                    r["name"].set(label or ("Dose " + ip.split(".")[-1]))
                self.log("%s: \u00fcbernommen%s" % (ip, (" (%s)" % label) if label else ""))
                self.save_cfg()
                self.action(i, "info")
                return
        self.log("%s gefunden - aber keine freie Zeile mehr" % ip)

    def start_scan(self):
        if self._scan["running"]:
            self._scan["stop"] = True
            self.log("Suche wird abgebrochen ...")
            return
        subs = subnets_from_ips(local_ipv4s())
        if not subs:
            self.log("Kein lokales Netz gefunden.")
            return
        self._scan.update(running=True, stop=False)
        self.scan_status.set("Suche l\u00e4uft ...")
        self.log("Suche in %s0/24 ..." % ", ".join(subs))

        def worker():
            found = {}
            try:
                def on_bc(ip, info):
                    found[ip] = info
                    lab = _type_label(info.get("type"), info.get("model"))
                    self.log("gefunden: %s auf %s (%s)" % (lab, ip, info.get("enc") or "?"))
                    if (info.get("type") or "").upper() in ("SMART.TAPOPLUG", "SMART.KASAPLUG", "IOT.SMARTPLUGSWITCH") \
                            or (info.get("model") or "").upper().startswith(("P1", "P3", "KP", "HS1")):
                        self.ui_call(lambda i=ip: self.adopt_ip(i))
                discover_broadcast(timeout=4.0, packets=3, on_found=on_bc, stop_flag=lambda: self._scan["stop"])
                if not self._scan["stop"]:
                    self.ui_call(lambda: self.scan_status.set("Port-80-Suche ..."))

                    def on_sw(ip):
                        if ip not in found:
                            found[ip] = {}
                            self.log("gefunden (Port 80): Tapo-Ger\u00e4t auf %s" % ip)
                            self.ui_call(lambda i=ip: self.adopt_ip(i))

                    def prog(d, t):
                        if d % 32 == 0 or d == t:
                            self.ui_call(lambda: self.scan_status.set("Port-80-Suche %d/%d" % (d, t)))
                    scan_network(subs, progress=prog, found_cb=on_sw, stop_flag=lambda: self._scan["stop"])
                self.log("Suche %s. Gefunden: %d" % ("abgebrochen" if self._scan["stop"] else "fertig", len(found)))
            except Exception as e:
                self.log("Such-Fehler: %s" % _short(e))
            finally:
                self._scan.update(running=False, stop=False)
                self.ui_call(lambda: self.scan_status.set(""))
        threading.Thread(target=worker, daemon=True).start()

    # ---- Einstellungen
    def _load_cfg(self):
        try:
            with open(self.CFG, "r", encoding="utf-8") as f:
                d = json.load(f)
        except Exception:
            return
        self.email_var.set(d.get("email", ""))
        self.pass_var.set(d.get("pass", ""))
        self.email2_var.set(d.get("email2", ""))
        self.pass2_var.set(d.get("pass2", ""))
        self.auto_var.set(bool(d.get("auto", True)))
        for i, p in enumerate(d.get("plugs", [])[:self.NPLUGS]):
            self.rows[i]["name"].set(p.get("name", ""))
            self.rows[i]["ip"].set(p.get("ip", ""))
            self.rows[i]["acc"].set(p.get("konto", "Auto") or "Auto")

    def save_cfg(self):
        try:
            sv = self.save_var.get()
            d = {"email": self.email_var.get(), "pass": self.pass_var.get() if sv else "",
                 "email2": self.email2_var.get(), "pass2": self.pass2_var.get() if sv else "",
                 "auto": bool(self.auto_var.get()),
                 "plugs": [{"name": r["name"].get(), "ip": r["ip"].get(), "konto": r["acc"].get()} for r in self.rows]}
            with open(self.CFG, "w", encoding="utf-8") as f:
                json.dump(d, f, indent=2)
        except Exception as e:
            self.log("Einstellungen speichern fehlgeschlagen: %s" % e)

    def save_state(self):
        self.save_cfg()

    def addr_reload_row(self, idx):
        self.save_cfg()
        studio_recheck(self, 1200)
        ip = addr_clean(self.rows[idx]["ip"].get())
        if ip != self.rows[idx]["ip"].get().strip():
            self.rows[idx]["ip"].set(ip)
        if not ip:
            self._show(idx, "#636366", "-", "")
            return
        if not (self.email_var.get().strip() and self.pass_var.get()):
            studio_toast("Steckdose %d: Adresse gespeichert - E-Mail/Passwort fehlen" % (idx + 1), "warn")
        self.action(idx, "info")

    def addr_reload(self):
        for p in self.plugs.values():
            p.auth_block_until = 0.0
            p.sess.ready = False
        self.all_rows("info")
        studio_recheck(self, 300)

    def status_targets(self):
        return [(tapo_hostport(r["ip"].get())[0], tapo_hostport(r["ip"].get())[1])
                for r in self.rows if r["ip"].get().strip()]


def _short(exc):
    s = str(exc)
    return s if len(s) < 240 else s[:240] + " ..."


# ============================================================================
# ============================================================================
#  MODUL 3  -  STEGOS  (Beyerdynamic Stegos RS ueber CP3-Bridge, TCP ASCII)
# ============================================================================
# ============================================================================
STG_DEFAULT_IP = "192.168.1.120"
STG_DEFAULT_PORT = 5001
STG_CH_COUNT = 4
STG_VOL_MIN = 0
STG_VOL_MAX = 100
STG_SAMPLERATE = 48000      # Pegelmessung immer mit 48 kHz (Dante-Standard, v1.7.5)
STG_EOL = "\r"
STG_DB_FLOOR = -60.0

STG_PROTO = {
    "ch_active": "CH{ch}A{st}", "ch_mute": "CH{ch}M{st}",
    "ch_volup": "CH{ch}VU", "ch_voldn": "CH{ch}VD", "ch_volset": "CH{ch}V={val}",
    "g_mute": "GM{st}", "m_volup": "MVU", "m_voldn": "MVD", "m_volset": "MV={val}",
    "poff": "POFF", "rf": "RF{band}",
    "poll_ch": "?CH", "poll_mute": "?MU", "poll_vol": "?VL",
    "poll_bat": "?BT", "poll_rf": "?RF", "poll_alc": "?AL",
}
STG_FB_CH = {
    "vol":  re.compile(r"^CH([1-4])VOL=(-?\d+)", re.I),
    "bat":  re.compile(r"^CH([1-4])BAT=([NTFE])", re.I),
    "blvl": re.compile(r"^CH([1-4])BLVL=(\d+)", re.I),
    "mid":  re.compile(r"^CH([1-4])MID=(\S*)", re.I),
    "act":  re.compile(r"^CH([1-4])ACT=([01])", re.I),
    "mute": re.compile(r"^CH([1-4])MUTE=([01])", re.I),
    "sync": re.compile(r"^CH([1-4])SYNC=([01])", re.I),
}
STG_FB_G = {
    "gmute": re.compile(r"^GMUTE=([01])", re.I),
    "rf":    re.compile(r"^RF=([HML])", re.I),
    "mvol":  re.compile(r"^MVOL=(-?\d+)", re.I),
}
STG_BATT_TXT = {"N": "Kein", "T": "Trickle", "F": "Fast", "E": "Fehler"}
STG_RF_TXT = {"H": "High", "M": "Mid", "L": "Low"}


def stg_dbfs_pct(peak):
    try:
        peak = float(peak)
    except (ValueError, TypeError):
        return 0.0
    if peak <= 1e-6:
        return 0.0
    db = 20.0 * math.log10(min(peak, 1.0))
    pct = (db - STG_DB_FLOOR) / (0.0 - STG_DB_FLOOR) * 100.0
    return max(0.0, min(100.0, pct))


class LevelMeter(object):
    def __init__(self, parent, width=200, height=16):
        self.w = width
        self.h = height
        self.val = 0
        self.cv = tk.Canvas(parent, width=width, height=height,
                            highlightthickness=0, highlightbackground="#1C1C1E",
                            background="#1C1C1E")
        self._draw()

    def grid(self, **kw):
        self.cv.grid(**kw)

    def set_level(self, val, hold=None, text=None):
        # v1.8.1: optionale Peak-Hold-Marke (0..100) und eigener Wert-Text;
        # neu gezeichnet wird nur bei Aenderung (spart CPU bei vielen Metern)
        try:
            v = int(round(float(val)))
        except (ValueError, TypeError):
            return
        v = max(0, min(100, v))
        h = None if hold is None else max(0, min(100, int(round(hold))))
        key = (v, h, text)
        if key == getattr(self, "_last", None):
            return
        self._last = key
        self.val = v
        self.hold = h
        self.text = text
        self._draw()

    def _color(self, pct):
        if pct >= 90:
            return "#FF453A"
        if pct >= 70:
            return "#FFD60A"
        return "#30D158"

    def _draw(self):
        self.cv.delete("all")
        seg = 25
        gap = 1
        sw = (self.w - 2 - (seg - 1) * gap) / float(seg)
        lit = int(round(self.val / 100.0 * seg))
        x = 1
        for i in range(seg):
            pct = (i + 1) * 100.0 / seg
            col = self._color(pct) if i < lit else "#2C2C2E"
            self.cv.create_rectangle(x, 1, x + sw, self.h - 1, fill=col, width=0)
            x += sw + gap
        h = getattr(self, "hold", None)
        if h is not None and h > 0:
            hx = 1 + (self.w - 2) * h / 100.0
            self.cv.create_rectangle(hx - 2, 1, hx, self.h - 1, fill="#ffffff", width=0)
        txt = getattr(self, "text", None)
        if self.h >= 12:
            self.cv.create_text(self.w - 3, self.h / 2, anchor="e",
                                text=str(self.val) if txt is None else txt,
                                fill="#c8c8c8", font=("Consolas", 8))


class StgTcpClient(object):
    def __init__(self, rx_queue, log_queue):
        self.sock = None
        self.rx_q = rx_queue
        self.log_q = log_queue
        self.reader = None
        self.running = False
        self.buf = ""

    def is_open(self):
        return self.sock is not None

    def connect(self, ip, port):
        self.disconnect()
        try:
            s = socket.create_connection((ip, int(port)), timeout=4.0)
            s.settimeout(0.2)
            self.sock = s
            self.running = True
            self.buf = ""
            self.reader = threading.Thread(target=self._read_loop, args=(s,), daemon=True)
            self.reader.start()
            self.log_q.put(("sys", "Verbunden mit %s:%s" % (ip, port)))
            return True
        except Exception as ex:
            self.log_q.put(("err", "Verbindung fehlgeschlagen: %s" % ex))
            self.sock = None
            return False

    def disconnect(self):
        self.running = False
        if self.sock is not None:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None
            self.log_q.put(("sys", "Getrennt"))

    def send(self, text):
        if self.sock is None:
            self.log_q.put(("err", "Nicht verbunden - '%s' nicht gesendet" % text))
            return
        try:
            self.sock.sendall((text + STG_EOL).encode("ascii", "ignore"))
            self.log_q.put(("tx", text))
        except Exception as ex:
            self.log_q.put(("err", "Sendefehler: %s" % ex))
            self.disconnect()

    def _read_loop(self, sock):
        # v1.8.0: Reader gehoert zu genau einem Socket; bei Abbruch durch die
        # Gegenstelle wird die Verbindung als getrennt gemeldet.
        while self.running and self.sock is sock:
            try:
                data = sock.recv(4096)
            except socket.timeout:
                continue
            except Exception:
                break
            if not data:
                break
            self.buf += data.decode("ascii", "ignore")
            while True:
                idx = -1
                for ch in ("\r", "\n"):
                    p = self.buf.find(ch)
                    if p != -1 and (idx == -1 or p < idx):
                        idx = p
                if idx == -1:
                    break
                line = self.buf[:idx].strip()
                self.buf = self.buf[idx + 1:]
                if line:
                    self.log_q.put(("rx", line))
                    self.rx_q.put(line)
        if self.sock is sock:
            try:
                sock.close()
            except Exception:
                pass
            self.sock = None
            self.running = False
            self.log_q.put(("err", "Verbindung von der Gegenstelle beendet"))


def stg_config_path():
    return os.path.join(_base_dir(), "stegos_config.json")


def stg_load_config():
    try:
        with open(stg_config_path(), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def stg_save_config(cfg):
    try:
        with open(stg_config_path(), "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


class StegosModule(ttk.Frame):
    """Layer: Stegos Control Panel (TCP + optionale PC-Pegelmessung)."""

    def __init__(self, parent):
        super().__init__(parent)
        self.cfg = stg_load_config()
        self.rx_q = queue.Queue()
        self.log_q = queue.Queue()
        self.client = StgTcpClient(self.rx_q, self.log_q)

        self.ch_vol = {}
        self.ch_last_sent = {}
        self.bat_stat = {}
        self.bat_lvl = {}
        self.m_last_sent = None
        self.fb = {}

        self.demo = None
        self._demo_ph = 0
        self._stream = None
        self._peaks = []
        self.pegel_in = None
        self.pegel_out = None
        self.disp_in = 0.0
        self.disp_out = 0.0
        self.in_ch = None
        self.out_ch = None
        # v1.8.1: Meter je Mikrofon (Index 0..3 = Mic 1..4, 4 = Ausgang/Summe)
        self.mic_ch = []
        self.spin_mics = []
        self.m_peak = []
        self.m_rms = []
        self.m_db = []
        self.m_clip = []
        self._rms = []
        self._clipf = []
        self.mst = [dict(pk=0.0, rms=0.0, hold=0.0, hold_t=0, clip_t=0, db=None) for _ in range(5)]
        self.vol_meter = {}
        self.bat_meter = {}
        self.mvol_meter = None
        self.audio_status = None
        self.dev_combo = None
        self.btn_audio = None

        # v1.7.5: Inhalt in scrollbarem Bereich - passt auf kleine Bildschirme
        cv = tk.Canvas(self, highlightthickness=0, bg=THEME["bg"])
        vsb = ttk.Scrollbar(self, orient="vertical", command=cv.yview)
        hsb = ttk.Scrollbar(self, orient="horizontal", command=cv.xview)
        cv.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        cv.pack(side="left", fill="both", expand=True)
        self.body = ttk.Frame(cv)
        win = cv.create_window((0, 0), window=self.body, anchor="nw")

        def _fit(_e=None):
            cv.configure(scrollregion=cv.bbox("all"))
            # Breite an das Fenster anpassen, solange der Inhalt hineinpasst
            need = self.body.winfo_reqwidth()
            cv.itemconfigure(win, width=max(need, cv.winfo_width()))
        self.body.bind("<Configure>", _fit)
        cv.bind("<Configure>", _fit)
        cv.bind("<Enter>", lambda e: cv.bind_all(
            "<MouseWheel>", lambda ev: cv.yview_scroll(int(-ev.delta / 120), "units")))
        cv.bind("<Leave>", lambda e: cv.unbind_all("<MouseWheel>"))
        self._build_ui()
        self.after(80, self._pump)
        self.after(60, self._audio_tick)

    def _build_ui(self):
        pad = dict(padx=4, pady=3)
        top = ttk.LabelFrame(self.body, text="Verbindung")
        top.grid(row=0, column=0, sticky="ew", padx=6, pady=6)
        ttk.Label(top, text="IP").grid(row=0, column=0, **pad)
        self.var_ip = tk.StringVar(value=self.cfg.get("ip", STG_DEFAULT_IP))
        self.e_ip = ttk.Entry(top, textvariable=self.var_ip, width=15)
        self.e_ip.grid(row=0, column=1, **pad)
        ttk.Label(top, text="Port").grid(row=0, column=2, **pad)
        self.var_port = tk.StringVar(value=str(self.cfg.get("port", STG_DEFAULT_PORT)))
        self.e_port = ttk.Entry(top, textvariable=self.var_port, width=6)
        self.e_port.grid(row=0, column=3, **pad)
        self._aw = watch_addr(self, [self.e_ip, self.e_port], self.addr_reload, name="Mics")
        self._addr_busy = False
        self.btn_conn = ttk.Button(top, text="Verbinden", command=self._toggle_conn)
        self.btn_conn.grid(row=0, column=4, **pad)
        self.var_state = tk.StringVar(value="getrennt")
        self.lbl_state = ttk.Label(top, textvariable=self.var_state, foreground="#FF453A")
        self.lbl_state.grid(row=0, column=5, **pad)

        chans = ttk.Frame(self.body)
        chans.grid(row=1, column=0, sticky="ew", padx=6)
        for ch in range(1, STG_CH_COUNT + 1):
            self._build_channel(chans, ch, ch - 1)

        mg = ttk.LabelFrame(self.body, text="Master / Global")
        mg.grid(row=2, column=0, sticky="ew", padx=6, pady=6)
        ttk.Button(mg, text="Glob Mute", command=lambda: self._snd("g_mute", st="1")).grid(row=0, column=0, **pad)
        ttk.Button(mg, text="Glob UnMute", command=lambda: self._snd("g_mute", st="0")).grid(row=0, column=1, **pad)
        ttk.Button(mg, text="Glob Tgl", command=lambda: self._snd("g_mute", st="T")).grid(row=0, column=2, **pad)
        ttk.Button(mg, text="Power-Off Mics", style="Danger.TButton",
                   command=lambda: self._snd("poff")).grid(row=0, column=3, padx=(16, 4), pady=3)
        ttk.Button(mg, text="MVol -", command=lambda: self._snd("m_voldn")).grid(row=1, column=0, **pad)
        ttk.Button(mg, text="MVol +", command=lambda: self._snd("m_volup")).grid(row=1, column=1, **pad)
        self.m_vol = tk.IntVar(value=50)
        ttk.Scale(mg, from_=STG_VOL_MIN, to=STG_VOL_MAX, orient="horizontal", length=160,
                  variable=self.m_vol, command=self._on_mvol).grid(row=1, column=2, columnspan=2,
                                                                    sticky="w", **pad)
        self.var_gmute = tk.StringVar(value="-")
        self.var_rf = tk.StringVar(value="-")
        self.var_mvol = tk.StringVar(value="-")
        sf = ttk.Frame(mg)
        sf.grid(row=2, column=0, columnspan=4, sticky="w", pady=(2, 2))
        ttk.Label(sf, text="GMute:").grid(row=0, column=0, sticky="e", padx=(4, 2))
        ttk.Label(sf, textvariable=self.var_gmute, width=8, foreground="#0A84FF").grid(row=0, column=1, sticky="w")
        ttk.Label(sf, text="RF-Band:").grid(row=0, column=2, sticky="e", padx=(12, 2))
        ttk.Label(sf, textvariable=self.var_rf, width=8, foreground="#0A84FF").grid(row=0, column=3, sticky="w")
        ttk.Label(sf, text="MVol:").grid(row=0, column=4, sticky="e", padx=(12, 2))
        ttk.Label(sf, textvariable=self.var_mvol, width=8, foreground="#0A84FF").grid(row=0, column=5, sticky="w")

        self._build_presets(row=3)
        self._build_audio_frame(row=4)

        rf = ttk.LabelFrame(self.body, text="RF-Band / Diagnose")
        rf.grid(row=5, column=0, sticky="ew", padx=6, pady=(0, 6))
        ttk.Label(rf, text="RF-Band:").grid(row=0, column=0, **pad)
        ttk.Button(rf, text="High", command=lambda: self._snd("rf", band="H")).grid(row=0, column=1, **pad)
        ttk.Button(rf, text="Mid", command=lambda: self._snd("rf", band="M")).grid(row=0, column=2, **pad)
        ttk.Button(rf, text="Low", command=lambda: self._snd("rf", band="L")).grid(row=0, column=3, **pad)
        ttk.Label(rf, text="Poll:").grid(row=1, column=0, **pad)
        pr = ttk.Frame(rf)
        pr.grid(row=1, column=1, columnspan=6, sticky="w")
        polls = [("Kanal", "poll_ch"), ("Mute", "poll_mute"), ("Vol", "poll_vol"),
                 ("Batt", "poll_bat"), ("RF", "poll_rf"), ("Alloc", "poll_alc")]
        for col, (txt, key) in enumerate(polls):
            ttk.Button(pr, text=txt, width=6, command=lambda k=key: self._snd(k)).grid(row=0, column=col, padx=2, pady=3)
        ttk.Button(pr, text="Alle pollen", command=self._poll_all).grid(row=0, column=len(polls), padx=(8, 2), pady=3)

        mon = ttk.LabelFrame(self.body, text="ASCII-Monitor")
        mon.grid(row=6, column=0, sticky="nsew", padx=6, pady=(0, 6))
        self.txt = tk.Text(mon, height=6, width=70, state="disabled",
                           background="#1C1C1E", foreground="#d0d0d0", font=("Consolas", 9))
        self.txt.grid(row=0, column=0, sticky="nsew")
        sb = ttk.Scrollbar(mon, command=self.txt.yview)
        sb.grid(row=0, column=1, sticky="ns")
        self.txt.configure(yscrollcommand=sb.set)
        self.txt.tag_config("tx", foreground="#2e8b2e")
        self.txt.tag_config("rx", foreground="#0A84FF")
        self.txt.tag_config("err", foreground="#FF453A")
        self.txt.tag_config("sys", foreground="#8E8E93")
        mon.rowconfigure(0, weight=1)
        mon.columnconfigure(0, weight=1)
        self.body.rowconfigure(6, weight=1)
        self.body.columnconfigure(0, weight=1)

    def _build_presets(self, row):
        pad = dict(padx=4, pady=3)
        pf = ttk.LabelFrame(self.body, text="Presets (Kanal-Lautstaerke + Mute, client-seitig)")
        pf.grid(row=row, column=0, sticky="ew", padx=6, pady=(0, 6))
        ttk.Label(pf, text="Name:").grid(row=0, column=0, **pad)
        self.preset_name = tk.StringVar()
        self.cmb_preset = ttk.Combobox(pf, textvariable=self.preset_name, width=22,
                                       values=list(self.cfg.get("presets", {}).keys()))
        self.cmb_preset.grid(row=0, column=1, **pad)
        ttk.Button(pf, text="Speichern", command=self._preset_save).grid(row=0, column=2, **pad)
        ttk.Button(pf, text="Abrufen", command=self._preset_recall).grid(row=0, column=3, **pad)
        ttk.Button(pf, text="Loeschen", command=self._preset_delete).grid(row=0, column=4, **pad)
        ttk.Label(pf, foreground="#8E8E93",
                  text="Speichert je Kanal Lautstaerke + Mute-Zustand und stellt sie beim "
                       "Abrufen ueber die normalen CH..V= / CH..M-Befehle wieder her.",
                  wraplength=640, justify="left").grid(
            row=1, column=0, columnspan=5, sticky="w", padx=4, pady=(0, 4))

    def _preset_snapshot(self):
        snap = {}
        for ch in range(1, STG_CH_COUNT + 1):
            fb_vol = self.fb.get((ch, "vol"))
            vol_txt = fb_vol.get() if fb_vol is not None else "-"
            try:
                vol = int(vol_txt)
            except Exception:
                vol = self.ch_vol.get(ch, tk.IntVar(value=50)).get()
            fb_mute = self.fb.get((ch, "mute"))
            muted = (fb_mute is not None and fb_mute.get() == "muted")
            snap[str(ch)] = {"vol": vol, "mute": muted}
        return snap

    def _preset_save(self):
        name = self.preset_name.get().strip()
        if not name:
            messagebox.showwarning(APP_NAME, "Bitte einen Preset-Namen eingeben.")
            return
        presets = self.cfg.setdefault("presets", {})
        presets[name] = self._preset_snapshot()
        stg_save_config(self.cfg)
        vals = list(presets.keys())
        self.cmb_preset["values"] = vals
        self._log("sys", "Preset '%s' gespeichert (%d Kanaele)." % (name, STG_CH_COUNT))

    def _preset_recall(self):
        name = self.preset_name.get().strip()
        presets = self.cfg.get("presets", {})
        snap = presets.get(name)
        if not snap:
            messagebox.showwarning(APP_NAME, "Preset '%s' nicht gefunden." % name)
            return
        if not self.client.is_open():
            messagebox.showwarning(APP_NAME, "Nicht verbunden.")
            return
        for ch_str, d in snap.items():
            ch = int(ch_str)
            vol = d.get("vol")
            if vol is not None:
                self._snd("ch_volset", ch=ch, val=int(vol))
                if ch in self.ch_vol:
                    self.ch_vol[ch].set(int(vol))
            self._snd("ch_mute", ch=ch, st=("1" if d.get("mute") else "0"))
        self._log("sys", "Preset '%s' abgerufen." % name)

    def _preset_delete(self):
        name = self.preset_name.get().strip()
        presets = self.cfg.get("presets", {})
        if name in presets:
            del presets[name]
            stg_save_config(self.cfg)
            self.cmb_preset["values"] = list(presets.keys())
            self._log("sys", "Preset '%s' geloescht." % name)

    def _build_audio_frame(self, row):
        pad = dict(padx=4, pady=3)
        af = ttk.LabelFrame(self.body, text="Pegel-Messung (PC-Audio / ASIO, z.B. Dante Virtual Soundcard)")
        af.grid(row=row, column=0, sticky="ew", padx=6, pady=(0, 6))
        if not HAVE_AUDIO:
            ttk.Label(af, foreground="#FF453A",
                      text="sounddevice/numpy fehlen - Messung deaktiviert. "
                           "Installieren: pip install sounddevice numpy").grid(
                row=0, column=0, columnspan=8, padx=6, pady=6, sticky="w")
            return
        ttk.Label(af, text="Audio-Geraet:").grid(row=0, column=0, sticky="e", **pad)
        self.dev_combo = ttk.Combobox(af, width=42, state="readonly")
        self.dev_combo.grid(row=0, column=1, columnspan=3, sticky="w", **pad)
        self.dev_combo.bind("<<ComboboxSelected>>", lambda e: self._on_dev_select())
        ttk.Button(af, text="Aktualisieren", command=lambda: self._refresh_devices(True)).grid(
            row=0, column=4, **pad)
        self.use_asio = tk.BooleanVar(value=bool(self.cfg.get("use_asio", True)))
        ttk.Checkbutton(af, text="ASIO verwenden (Neustart)", variable=self.use_asio,
                        command=self._on_asio_toggle).grid(row=1, column=0, columnspan=2, sticky="w", padx=6)
        ctl = ttk.Frame(af)
        ctl.grid(row=4, column=0, columnspan=6, sticky="w", pady=(0, 4))
        self.btn_audio = ttk.Button(ctl, text="Start", style="Accent.TButton", command=self._audio_toggle)
        self.btn_audio.pack(side="left", padx=4)
        self.demo = tk.BooleanVar(value=False)
        ttk.Checkbutton(ctl, text="Demo (Sichttest)", variable=self.demo).pack(side="left", padx=10)
        self.audio_status = tk.StringVar(value="gestoppt")
        ttk.Label(ctl, textvariable=self.audio_status, foreground="#0A84FF",
                  wraplength=520, justify="left").pack(side="left", padx=6)
        # v1.8.1: eigener Eingangskanal je Mikrofon (Mic 1..4) + Ausgang/Summe
        mics = self.cfg.get("audio_mic_ch")
        if not isinstance(mics, list) or len(mics) != STG_CH_COUNT:
            first = int(self.cfg.get("audio_in_ch", 1) or 1)
            mics = [first] + [first + i for i in range(1, STG_CH_COUNT)]
        mt = ttk.Frame(af)
        mt.grid(row=2, column=0, columnspan=6, sticky="w", padx=4, pady=(4, 2))
        for col, txt in enumerate(("", "Kanal", "Peak", "RMS", "Peak-Hold", "Clip")):
            ttk.Label(mt, text=txt, foreground="#8E8E93").grid(row=0, column=col, padx=3, sticky="w")
        for i in range(STG_CH_COUNT + 1):
            r = i + 1
            name = ("Mic %d" % (i + 1)) if i < STG_CH_COUNT else "Ausgang"
            ttk.Label(mt, text=name).grid(row=r, column=0, sticky="w", padx=3, pady=1)
            if i < STG_CH_COUNT:
                var = tk.IntVar(value=int(mics[i]))
                self.mic_ch.append(var)
            else:
                var = tk.IntVar(value=int(self.cfg.get("audio_out_ch", STG_CH_COUNT + 1)))
                self.out_ch = var
            sp = ttk.Spinbox(mt, from_=1, to=64, width=4, textvariable=var, command=self._on_ch_change)
            sp.grid(row=r, column=1, sticky="w", padx=3)
            sp.bind("<FocusOut>", lambda e: self._on_ch_change())
            self.spin_mics.append(sp)
            pk = LevelMeter(mt, width=230, height=14)
            pk.grid(row=r, column=2, padx=3, pady=1)
            rm = LevelMeter(mt, width=180, height=14)
            rm.grid(row=r, column=3, padx=3, pady=1)
            dbv = tk.StringVar(value="-inf")
            ttk.Label(mt, textvariable=dbv, width=9, foreground="#0A84FF").grid(row=r, column=4, padx=3)
            led = tk.Canvas(mt, width=14, height=14, highlightthickness=0, bg=THEME["bg"])
            dot = led.create_oval(2, 2, 12, 12, fill="#3A3A3C", outline="")
            led.grid(row=r, column=5, padx=3)
            self.m_peak.append(pk)
            self.m_rms.append(rm)
            self.m_db.append(dbv)
            self.m_clip.append((led, dot))
        self.in_ch = self.mic_ch[0]
        self.spin_in = self.spin_mics[0]
        self.spin_out = self.spin_mics[-1]
        ttk.Label(mt, text="Master").grid(row=STG_CH_COUNT + 2, column=0, sticky="w", padx=3, pady=(4, 1))
        ttk.Label(mt, text="Stegos", foreground="#8E8E93").grid(row=STG_CH_COUNT + 2, column=1, sticky="w", padx=3)
        self.mvol_meter = LevelMeter(mt, width=230, height=14)
        self.mvol_meter.grid(row=STG_CH_COUNT + 2, column=2, padx=3, pady=(4, 1))
        ttk.Label(mt, text="Master-Volume (Stellwert)", foreground="#8E8E93").grid(
            row=STG_CH_COUNT + 2, column=3, columnspan=3, sticky="w", padx=3)
        self.lbl_devinfo = ttk.Label(af, text="", foreground="#8E8E93")
        self.lbl_devinfo.grid(row=1, column=2, columnspan=4, sticky="w", padx=6)
        self._chmap = {}
        self._ch_restart = None
        note = ""
        if AUDIO_IMPORT_NOTE:
            note = AUDIO_IMPORT_NOTE
        elif os.name == "nt" and not AUDIO_ASIO:
            note = ("ASIO aus - ASIO-Geraete fehlen in der Liste. Dante Virtual Soundcard dann im "
                    "WDM-Modus betreiben (erscheint als normales Windows-Geraet).")
        self.lbl_asio_note = ttk.Label(af, foreground="#FF9F0A", text=note, wraplength=640,
                                       justify="left")
        self.lbl_asio_note.grid(row=5, column=0, columnspan=6, sticky="w", padx=6)
        self.pegel_in = self.m_peak[0]
        self.pegel_out = self.m_peak[-1]
        self._refresh_devices()

    def _build_channel(self, parent, ch, col):
        pad = dict(padx=3, pady=2)
        f = ttk.LabelFrame(parent, text="Kanal %d" % ch)
        f.grid(row=0, column=col, sticky="n", padx=4, pady=2)
        ttk.Button(f, text="Aktiv", width=7, command=lambda: self._snd("ch_active", ch=ch, st="1")).grid(row=0, column=0, **pad)
        ttk.Button(f, text="Inaktiv", width=7, command=lambda: self._snd("ch_active", ch=ch, st="0")).grid(row=0, column=1, **pad)
        ttk.Button(f, text="Akt Tgl", width=7, command=lambda: self._snd("ch_active", ch=ch, st="T")).grid(row=1, column=0, **pad)
        ttk.Button(f, text="Mute", width=7, command=lambda: self._snd("ch_mute", ch=ch, st="1")).grid(row=2, column=0, **pad)
        ttk.Button(f, text="UnMute", width=7, command=lambda: self._snd("ch_mute", ch=ch, st="0")).grid(row=2, column=1, **pad)
        ttk.Button(f, text="Mute Tgl", width=7, command=lambda: self._snd("ch_mute", ch=ch, st="T")).grid(row=3, column=0, **pad)
        ttk.Button(f, text="Vol +", width=6, command=lambda: self._snd("ch_volup", ch=ch)).grid(row=4, column=0, **pad)
        ttk.Button(f, text="Vol -", width=6, command=lambda: self._snd("ch_voldn", ch=ch)).grid(row=4, column=1, **pad)
        v = tk.IntVar(value=50)
        self.ch_vol[ch] = v
        self.ch_last_sent[ch] = None
        ttk.Scale(f, from_=STG_VOL_MIN, to=STG_VOL_MAX, orient="horizontal", length=110, variable=v,
                  command=lambda val, c=ch: self._on_chvol(c, val)).grid(row=5, column=0, columnspan=2, **pad)
        ttk.Separator(f, orient="horizontal").grid(row=6, column=0, columnspan=2, sticky="ew", pady=4)
        rows = [("Status", "active"), ("Mute", "mute"), ("Vol", "vol"),
                ("Batterie", "batt"), ("MU-ID", "muid"), ("RF", "rf"), ("Sync", "sync")]
        r = 7
        for label, key in rows:
            ttk.Label(f, text=label + ":").grid(row=r, column=0, sticky="w", padx=3)
            var = tk.StringVar(value="-")
            self.fb[(ch, key)] = var
            ttk.Label(f, textvariable=var, width=10, foreground="#0A84FF").grid(row=r, column=1, sticky="w", padx=3)
            r += 1
        # v1.8.1: Meter aus dem Stegos-Feedback (Volume-Stellwert, Batterie)
        ttk.Label(f, text="Vol:").grid(row=r, column=0, sticky="w", padx=3, pady=(4, 0))
        self.vol_meter[ch] = LevelMeter(f, width=86, height=12)
        self.vol_meter[ch].grid(row=r, column=1, sticky="w", padx=3, pady=(4, 0))
        ttk.Label(f, text="Akku:").grid(row=r + 1, column=0, sticky="w", padx=3, pady=(2, 4))
        bmeter = LevelMeter(f, width=86, height=12)
        # Akku: ganzer Balken in einer Farbe nach Ladestand (gruen/gelb/rot)
        bmeter._color = lambda pct, m=bmeter: ("#30D158" if m.val > 40 else
                                               ("#FFD60A" if m.val > 20 else "#FF453A"))
        self.bat_meter[ch] = bmeter
        self.bat_meter[ch].grid(row=r + 1, column=1, sticky="w", padx=3, pady=(2, 4))

    @staticmethod
    def _hostapi_name(d):
        try:
            return _sd.query_hostapis(int(d.get("hostapi", 0)))["name"]
        except Exception:
            return "?"

    def _refresh_devices(self, reinit=False):
        """Geraeteliste lesen. reinit=True (Knopf Aktualisieren) startet PortAudio
        neu, damit spaeter gestartete Geraete (DVS) erscheinen - NICHT beim
        Programmstart (v1.7.6: das Neu-Initialisieren direkt nach dem Import
        lieferte mit der ASIO-Bibliothek eine leere Liste)."""
        if not HAVE_AUDIO:
            return
        vals = []
        default_idx = None
        err = None
        n_all = 0
        apis = []
        if reinit and self._stream is None:
            try:
                _sd._terminate()
            except Exception as ex:
                err = "Neustart Audio (terminate): %s" % ex
            try:
                _sd._initialize()
            except Exception as ex:
                err = "Neustart Audio (initialize): %s" % ex
        try:
            devs = _sd.query_devices()
            n_all = len(devs)
            try:
                apis = [h.get("name", "?") for h in _sd.query_hostapis()]
            except Exception:
                apis = []
            try:
                default_idx = _sd.default.device[0]
            except Exception:
                default_idx = None
            for i, d in enumerate(devs):
                try:
                    nin = int(d.get("max_input_channels", 0))
                except Exception:
                    nin = 0
                if nin > 0:
                    vals.append("%d: %s  [%s, %d ch]" % (i, d.get("name", "?"),
                                                        self._hostapi_name(d), nin))
        except Exception as ex:
            err = "Geraeteliste-Fehler: %s" % ex
        self.dev_combo["values"] = vals
        cur = self.dev_combo.get()
        if vals and (not cur or cur not in vals):
            pick = None
            want = self.cfg.get("audio_dev", "")
            if want:                          # zuletzt benutztes Geraet (nach Name)
                pick = next((v for v in vals if v.split(":", 1)[1].strip() == want), None)
            if pick is None:                  # sonst Dante bevorzugen
                pick = next((v for v in vals if "dante" in v.lower() and "[ASIO" in v), None) \
                    or next((v for v in vals if "dante" in v.lower()), None)
            if pick is None and default_idx is not None:
                pick = next((v for v in vals if v.startswith("%d:" % default_idx)), None)
            self.dev_combo.set(pick or vals[0])
        elif not vals:
            self.dev_combo.set("")
        if vals:
            self._on_dev_select()
        if self.audio_status is not None and not self._stream:
            if err:
                self.audio_status.set(err)
            else:
                self.audio_status.set("%d Eingangsgeraet(e) von %d Geraeten | %s | Treiber: %s" % (
                    len(vals), n_all, "ASIO an" if AUDIO_ASIO else "ASIO aus",
                    ", ".join(apis) or "keine"))
        self._dev_diag = (len(vals), n_all, apis, err)
        if not vals and AUDIO_ASIO and getattr(self, "lbl_asio_note", None) is not None:
            self.lbl_asio_note.configure(
                text="Mit ASIO wurden keine Eingaenge gefunden. Haken 'ASIO verwenden' entfernen "
                     "und Programm neu starten - dann erscheinen die Windows-Geraete wieder "
                     "(Dante Virtual Soundcard dafuer auf WDM stellen).")

    def _on_asio_toggle(self):
        self.cfg["use_asio"] = bool(self.use_asio.get())
        stg_save_config(self.cfg)
        self.lbl_asio_note.configure(
            text="ASIO wird beim naechsten Programmstart %s. Bitte Programm neu starten." % (
                "eingeschaltet" if self.use_asio.get() else "ausgeschaltet"))

    def _sel_device(self):
        sel = self.dev_combo.get() if self.dev_combo is not None else ""
        if not sel:
            return None, None
        idx = int(sel.split(":", 1)[0])
        return idx, _sd.query_devices(idx)

    def _on_dev_select(self):
        try:
            idx, info = self._sel_device()
        except Exception:
            return
        if info is None:
            return
        maxin = int(info.get("max_input_channels", 0)) or 1
        # v1.9.3: nur die Obergrenze der Felder setzen - gespeicherte Kanaele
        # NICHT kuerzen (z.B. wenn beim Start die DVS noch nicht laeuft)
        for sp in self.spin_mics:
            sp.configure(to=maxin)
        dsr = int(info.get("default_samplerate") or 0)
        self.lbl_devinfo.configure(
            text="%s, %d Eingaenge, Messung mit 48000 Hz%s" % (
                self._hostapi_name(info), maxin,
                "" if dsr in (0, STG_SAMPLERATE) else " (Geraet meldet %d Hz)" % dsr),
            foreground="#8E8E93" if dsr in (0, STG_SAMPLERATE) else "#FF9F0A")
        if self._stream is not None and self.dev_combo.get() != getattr(self, "_stream_dev", None):
            self._audio_stop()
            self._audio_start()

    def _on_ch_change(self):
        # Kanalwechsel im laufenden Betrieb -> Stream mit neuen Kanaelen neu oeffnen
        if self._stream is None:
            return
        try:
            now = [int(v.get()) for v in self.mic_ch] + [int(self.out_ch.get())]
        except Exception:
            return
        if now == list(self.cfg.get("audio_mic_ch", [])) + [self.cfg.get("audio_out_ch")]:
            return          # v1.8.1: nichts geaendert (z.B. nur Fokuswechsel)
        if self._ch_restart is not None:
            self.after_cancel(self._ch_restart)
        self._ch_restart = self.after(400, self._restart_audio)

    def _restart_audio(self):
        self._ch_restart = None
        if self._stream is not None:
            self._audio_stop()
            self._audio_start()

    def _audio_toggle(self):
        if not HAVE_AUDIO:
            return
        if self._stream is not None:
            self._audio_stop()
        else:
            self._audio_start()

    def _audio_start(self):
        sel = self.dev_combo.get()
        if not sel:
            self.audio_status.set("kein Geraet gewaehlt")
            return
        try:
            idx, info = self._sel_device()
            maxin = int(info.get("max_input_channels", 0))
            if maxin < 1:
                raise ValueError("Geraet hat keinen Eingang")
            chans = []
            for var in self.mic_ch + [self.out_ch]:
                c = max(1, min(maxin, int(var.get())))
                if var.get() != c:
                    var.set(c)               # v1.9.3: Feld zeigt den wirklich gemessenen Kanal
                chans.append(c)
            ci, co = chans[0], chans[-1]
            sr = STG_SAMPLERATE          # fest 48 kHz, NICHT die Standardrate des Geraets
            is_asio = "ASIO" in self._hostapi_name(info).upper()
            extra = None
            if is_asio:
                # ASIO: nur die gewaehlten Kanaele oeffnen (Dante hat bis 64)
                wanted = sorted({c - 1 for c in chans})
                extra = _sd.AsioSettings(channel_selectors=wanted)
                nch = len(wanted)
                self._chmap = {c: pos for pos, c in enumerate(wanted)}
            else:
                nch = max(chans)
                self._chmap = {c: c for c in range(nch)}
            self._peaks = [0.0] * nch
            self._rms = [0.0] * nch
            self._clipf = [False] * nch
            self._stream_dev = sel
            self._stream = _sd.InputStream(samplerate=sr, device=idx, channels=nch,
                                           blocksize=1024, dtype="float32",
                                           extra_settings=extra,
                                           callback=self._audio_cb)
            self._stream.start()
            self.cfg["audio_dev"] = sel.split(":", 1)[1].strip()
            self.cfg["audio_in_ch"] = ci
            self.cfg["audio_out_ch"] = co
            self.cfg["audio_mic_ch"] = chans[:-1]
            self.audio_status.set("laeuft (Mics %s, Ausgang %d @ %d Hz%s)" % (
                "/".join(str(c) for c in chans[:-1]), co, sr, ", ASIO" if is_asio else ""))
            self.btn_audio.configure(text="Stop")
        except Exception as ex:
            msg = str(ex)
            if "sample rate" in msg.lower() or "-9997" in msg:
                msg += (" (Geraet laeuft nicht mit 48 kHz - in Windows-Sound bzw. Dante "
                        "Controller auf 48000 Hz stellen)")
            elif "Unanticipated host error" in msg or "-9999" in msg:
                msg += " (ASIO-Treiber belegt? DAW/andere App schliessen bzw. DVS gestartet?)"
            self.audio_status.set("Fehler: %s" % msg)
            # v1.8.0: halb geoeffneten Stream schliessen (sonst bleibt ASIO belegt)
            if self._stream is not None:
                try:
                    self._stream.close()
                except Exception:
                    pass
            self._stream = None

    def _audio_cb(self, indata, frames, timeinfo, status):
        try:
            # v1.9.3: Bloecke (21 ms) zwischen zwei Anzeige-Takten (60 ms) sammeln -
            # Hoechstwert/Clip gehen sonst verloren; der Takt setzt die Sammler zurueck
            a = _np.abs(indata)
            p = [float(x) for x in _np.max(a, axis=0)]
            r = [float(x) for x in _np.sqrt(_np.mean(_np.square(indata, dtype=_np.float64), axis=0))]
            old_p, old_r, old_c = self._peaks, self._rms, self._clipf
            if len(old_p) == len(p) and len(old_r) == len(r) and len(old_c) == len(p):
                self._peaks = [max(x, y) for x, y in zip(old_p, p)]
                self._rms = [max(x, y) for x, y in zip(old_r, r)]
                self._clipf = [c or (x >= 0.999) for c, x in zip(old_c, p)]
            else:
                self._peaks = p
                self._rms = r
                self._clipf = [x >= 0.999 for x in p]
        except Exception:
            pass

    def _audio_stop(self):
        if self._stream is not None:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception:
                pass
            self._stream = None
        if self.audio_status is not None:
            self.audio_status.set("gestoppt")
        if self.btn_audio is not None:
            self.btn_audio.configure(text="Start")

    def _audio_tick(self):
        # v1.8.1: Peak (schnell, Abfall), RMS (geglaettet), Peak-Hold 1,5 s,
        # Clip-LED 2 s haltend - fuer Mic 1..4 und Ausgang
        if self.m_peak:
            demo = self.demo is not None and self.demo.get()
            live = self._stream is not None and self._peaks
            peaks, rmss, clips = self._peaks, self._rms, self._clipf
            if live:
                # Sammler fuer den naechsten Takt zuruecksetzen (v1.9.3)
                n = len(peaks)
                self._peaks, self._rms, self._clipf = [0.0] * n, [0.0] * n, [False] * n
            if demo:
                self._demo_ph += 1
            for i, st in enumerate(self.mst):
                if i >= len(self.m_peak):
                    break
                pk_lin = rms_lin = 0.0
                clip = False
                if demo:
                    ph = self._demo_ph * 0.2 + i * 0.9
                    pk_lin = 10 ** ((-30 + 28 * math.sin(ph)) / 20.0)
                    rms_lin = pk_lin * 0.35
                    clip = math.sin(ph) > 0.995
                elif live:
                    var = self.mic_ch[i] if i < len(self.mic_ch) else self.out_ch
                    try:
                        k = self._chmap.get(int(var.get()) - 1, -1)
                    except Exception:
                        k = -1
                    if 0 <= k < len(peaks):
                        pk_lin = peaks[k]
                        rms_lin = rmss[k] if k < len(rmss) else 0.0
                        clip = clips[k] if k < len(clips) else False
                pk = stg_dbfs_pct(pk_lin)
                rm = stg_dbfs_pct(rms_lin)
                st["pk"] = max(pk, st["pk"] * 0.82)
                st["rms"] = st["rms"] * 0.6 + rm * 0.4
                if pk >= st["hold"]:
                    st["hold"] = pk
                    st["hold_t"] = 25
                    st["db"] = (20.0 * math.log10(pk_lin)) if pk_lin > 1e-6 else None
                elif st["hold_t"] > 0:
                    st["hold_t"] -= 1
                else:
                    st["hold"] = max(0.0, st["hold"] - 2.0)
                    if st["hold"] <= 0.0:
                        st["db"] = None
                if clip:
                    st["clip_t"] = 33
                elif st["clip_t"] > 0:
                    st["clip_t"] -= 1
                self.m_peak[i].set_level(st["pk"], hold=st["hold"], text="")
                self.m_rms[i].set_level(st["rms"], text="")
                txt = "-inf" if st["db"] is None else "%.1f dB" % st["db"]
                if self.m_db[i].get() != txt:
                    self.m_db[i].set(txt)
                led, dot = self.m_clip[i]
                col = "#FF453A" if st["clip_t"] > 0 else "#3A3A3C"
                if getattr(led, "_col", None) != col:
                    led._col = col
                    led.itemconfigure(dot, fill=col)
        self.after(60, self._audio_tick)

    def _on_chvol(self, ch, val):
        iv = int(float(val))
        if self.ch_last_sent[ch] != iv:
            self.ch_last_sent[ch] = iv
            self._snd("ch_volset", ch=ch, val=iv)

    def _on_mvol(self, val):
        iv = int(float(val))
        if self.m_last_sent != iv:
            self.m_last_sent = iv
            self._snd("m_volset", val=iv)

    def _snd(self, key, **kw):
        tmpl = STG_PROTO.get(key)
        if tmpl is None:
            return
        try:
            self.client.send(tmpl.format(**kw))
        except KeyError as ex:
            self.log_q.put(("err", "Fehlender Platzhalter %s fuer %s" % (ex, key)))

    def _poll_all(self):
        for k in ("poll_ch", "poll_mute", "poll_vol", "poll_bat", "poll_rf", "poll_alc"):
            self._snd(k)

    def _toggle_conn(self):
        if self._addr_busy:
            return
        self._aw.sync()
        if self.client.is_open():
            self.client.disconnect()
            self._set_state(False)
        else:
            self._connect_bg(addr_clean(self.var_ip.get()), self.var_port.get().strip())

    def _connect_bg(self, ip, port, toast=False):
        # v1.11.0: Verbindungsaufbau im Hintergrund (Fenster friert nicht ein)
        self._addr_busy = True
        self.var_state.set("verbinde ...")
        self.lbl_state.configure(foreground="#FF9F0A")
        self.btn_conn.configure(state="disabled")

        def done(ok, err):
            self._addr_busy = False
            self.btn_conn.configure(state="normal")
            ok = bool(ok) and err is None
            self._set_state(ok)
            if toast:
                studio_toast("Mics: %s %s:%s" % ("verbunden mit" if ok else "keine Verbindung zu",
                                                 ip, port), "ok" if ok else "bad")
            studio_recheck(self, 200)
        run_bg(lambda: self.client.connect(ip, port), done)

    # v1.11.0: neue Adresse sofort uebernehmen
    def addr_reload(self):
        if self._addr_busy:
            self.after(600, self.addr_reload)
            return
        ip = addr_clean(self.var_ip.get())
        if ip != self.var_ip.get().strip():
            self.var_ip.set(ip)
        self._aw.sync()
        self.save_state()
        self.client.disconnect()
        self._set_state(False)
        if ip:
            studio_toast("Mics: verbinde mit %s:%s ..." % (ip, self.var_port.get().strip()))
            self._connect_bg(ip, self.var_port.get().strip(), toast=True)

    def status_targets(self):
        ip = addr_clean(self.var_ip.get())
        return [(ip, port_of(self.var_port.get(), STG_DEFAULT_PORT))] if ip else []

    def _set_state(self, connected):
        if connected:
            self.var_state.set("verbunden")
            self.lbl_state.configure(foreground="#080")
            self.btn_conn.configure(text="Trennen")
        else:
            self.var_state.set("getrennt")
            self.lbl_state.configure(foreground="#FF453A")
            self.btn_conn.configure(text="Verbinden")

    def _pump(self):
        while True:
            try:
                line = self.rx_q.get_nowait()
            except queue.Empty:
                break
            self._parse_fb(line)
        while True:
            try:
                tag, line = self.log_q.get_nowait()
            except queue.Empty:
                break
            self._log(tag, line)
        if not self.client.is_open() and self.var_state.get() == "verbunden":
            self._set_state(False)
        self.after(80, self._pump)

    def _parse_fb(self, line):
        m = STG_FB_G["gmute"].match(line)
        if m:
            self.var_gmute.set("Mute" if m.group(1) == "1" else "offen")
            return
        m = STG_FB_G["rf"].match(line)
        if m:
            rf = STG_RF_TXT.get(m.group(1).upper(), m.group(1))
            self.var_rf.set(rf)
            for ch in range(1, STG_CH_COUNT + 1):
                self._fbset(ch, "rf", rf)
            return
        m = STG_FB_G["mvol"].match(line)
        if m:
            v = int(m.group(1))
            self.var_mvol.set("-" if v < 0 else str(v))
            if self.mvol_meter is not None:
                self.mvol_meter.set_level(max(0, v) * 100.0 / max(1, STG_VOL_MAX))
            return
        m = STG_FB_CH["vol"].match(line)
        if m:
            v = int(m.group(2))
            ch = int(m.group(1))
            self._fbset(ch, "vol", "-" if v < 0 else str(v))
            vm = self.vol_meter.get(ch)
            if vm is not None:
                vm.set_level(max(0, v) * 100.0 / max(1, STG_VOL_MAX), text="-" if v < 0 else None)
            return
        m = STG_FB_CH["bat"].match(line)
        if m:
            ch = int(m.group(1))
            self.bat_stat[ch] = m.group(2).upper()
            self._render_batt(ch)
            return
        m = STG_FB_CH["blvl"].match(line)
        if m:
            ch = int(m.group(1))
            self.bat_lvl[ch] = m.group(2)
            self._render_batt(ch)
            bm = self.bat_meter.get(ch)
            if bm is not None:
                lv = int(m.group(2))
                # Annahme: Prozent; Werte 0..5 werden als Balkenstufen (x20 %) gelesen
                pct = lv * 20 if lv <= 5 else min(100, lv)
                bm.set_level(pct, text=m.group(2))
            return
        m = STG_FB_CH["mid"].match(line)
        if m:
            ch = int(m.group(1))
            mid = m.group(2).strip()
            self._fbset(ch, "muid", mid if mid else "-")
            self._fbset(ch, "sync", "belegt" if mid else "frei")
            return
        m = STG_FB_CH["act"].match(line)
        if m:
            self._fbset(int(m.group(1)), "active", "aktiv" if m.group(2) == "1" else "frei")
            return
        m = STG_FB_CH["mute"].match(line)
        if m:
            self._fbset(int(m.group(1)), "mute", "muted" if m.group(2) == "1" else "offen")
            return
        m = STG_FB_CH["sync"].match(line)
        if m:
            self._fbset(int(m.group(1)), "sync", "used" if m.group(2) == "1" else "sync")
            return

    def _render_batt(self, ch):
        stat = self.bat_stat.get(ch)
        lvl = self.bat_lvl.get(ch)
        if stat is None and lvl is None:
            return
        txt = STG_BATT_TXT.get(stat, stat) if stat is not None else "?"
        if lvl is not None:
            txt += " (" + str(lvl) + ")"
        self._fbset(ch, "batt", txt)

    def _fbset(self, ch, key, val):
        var = self.fb.get((ch, key))
        if var is not None:
            var.set(val)

    def _log(self, tag, line):
        prefix = {"tx": ">> ", "rx": "<< ", "err": "!! ", "sys": "-- "}.get(tag, "   ")
        self.txt.configure(state="normal")
        self.txt.insert("end", prefix + line + "\n", tag)
        self.txt.see("end")
        if int(self.txt.index("end-1c").split(".")[0]) > 500:
            self.txt.delete("1.0", "100.0")
        self.txt.configure(state="disabled")

    def save_state(self):
        try:
            # bestehende Config (u.a. Presets) erhalten, nur Verbindung aktualisieren
            self.cfg["ip"] = self.var_ip.get().strip()
            self.cfg["port"] = self.var_port.get().strip()
            if self.mic_ch:
                try:
                    self.cfg["audio_mic_ch"] = [int(v.get()) for v in self.mic_ch]
                    self.cfg["audio_out_ch"] = int(self.out_ch.get())
                except Exception:
                    pass
            stg_save_config(self.cfg)
        except Exception:
            pass

    def shutdown(self):
        self.save_state()
        try:
            self._audio_stop()
        except Exception:
            pass
        try:
            self.client.disconnect()
        except Exception:
            pass


# ============================================================================
# ============================================================================
#  MODUL 4  -  BEAMER  Sharp XG-PH50X  (RS-232C over TCP, aus SharpPH50X.py)
# ============================================================================
# ============================================================================
SH_DEF_IP = "192.168.1.50"
SH_DEF_PORT = 10002
SH_DEF_USER = "admin"
SH_DEF_PASS = "admin"
SH_LOGIN_TIMEOUT = 6
SH_POLL_INTERVAL = 3
SH_DEBOUNCE = 0.3

SH_IN_CMD = {
    "contrast":     ["RAPI", "RBPI", "RCPI", "VAPI", "VBPI"],
    "bright":       ["RABR", "RBBR", "RCBR", "VABR", "VBBR"],
    "color":        ["RACO", "RBCO", "RCCO", "VACO", "VBCO"],
    "tint":         ["RATI", "RBTI", "RCTI", "VATI", "VBTI"],
    "red":          ["RARD", "RBRD", "RCRD", "VARD", "VBRD"],
    "green":        ["RAGN", "RBGN", "RCGN", "VAGN", "VBGN"],
    "blue":         ["RABE", "RBBE", "RCBE", "VABE", "VBBE"],
    "sharp":        ["RASH", "RBSH", "RCSH", "VASH", "VBSH"],
    "bright_boost": ["RAWE", "RBWE", "RCWE", "VAWE", "VBWE"],
}
SH_IN_PFX = ["RA", "RB", "RC", "VA", "VB"]
SH_ICHK_MAP = {"1": "RGB 1", "2": "RGB 2", "3": "DVI", "4": "Video 1", "5": "Video 2"}


class SharpClient:
    DISCONNECTED, CONNECTING, WAIT_LOGIN, WAIT_PASS, READY = range(5)

    def __init__(self, on_status, on_response, on_field):
        self.on_status = on_status
        self.on_response = on_response
        self.on_field = on_field
        self.state = self.DISCONNECTED
        self.sock = None
        self.ip, self.port = SH_DEF_IP, SH_DEF_PORT
        self.user, self.pwd = SH_DEF_USER, SH_DEF_PASS
        self.sent_fifo = []
        self.recv_buf = ""
        self.last_cmd_time = {}
        self.query_cb = {}
        self.on_ready = None
        self.on_log = lambda *_: None
        self.auto_reconnect = False
        self._stop = False
        self._connect_evt = threading.Event()
        self._want_connect = False
        self._gen = 0                       # v1.9.3: Sitzungs-Generation
        self._tx_lock = threading.Lock()    # v1.9.3: Senden aus UI- und Socket-Thread
        threading.Thread(target=self._loop, daemon=True).start()

    def _close_sock(self):
        try:
            if self.sock:
                self.sock.close()
        except Exception:
            pass

    def connect(self, ip, port, user, pwd):
        # v1.9.3: neue Generation - eine laufende Sitzung (z.B. alte IP) endet sofort
        self.ip, self.port = ip, int(port)
        self.user, self.pwd = user, pwd
        self._gen += 1
        self._want_connect = True
        self._close_sock()
        self._connect_evt.set()

    def disconnect(self):
        self._gen += 1
        self._want_connect = False
        self._close_sock()
        self.state = self.DISCONNECTED
        self.on_status("Getrennt")

    def send_raw(self, text, add_cr=True):
        if self.state != self.READY or not self.sock:
            self.on_log("RAW abgebrochen - nicht READY")
            return
        payload = text + ("\r" if add_cr else "")
        try:
            with self._tx_lock:
                self.sock.sendall(payload.encode("ascii", "ignore"))
            self.on_log("TX RAW " + repr(payload))
        except Exception as e:
            self.on_log("TX-Fehler: " + str(e))

    def register_query(self, cmd, fn):
        self.query_cb[cmd] = fn

    def build_cmd(self, cmd, param):
        c = ("%-4s" % cmd)[:4]
        p = ("%4s" % param)[:4]
        return c + p + "\r"

    @staticmethod
    def P(val, lo, hi):
        v = max(lo, min(hi, int(round(val))))
        return "%4d" % v

    def send(self, cmd, param):
        key = cmd + str(param)
        now = time.monotonic()
        if key in self.last_cmd_time and now - self.last_cmd_time[key] < SH_DEBOUNCE:
            return
        self.last_cmd_time[key] = now
        if self.state != self.READY or not self.sock:
            self.on_status("Nicht verbunden - " + cmd)
            return
        msg = self.build_cmd(cmd, param)
        try:
            with self._tx_lock:              # Senden + FIFO-Eintrag atomar (Antwort-Zuordnung)
                self.sock.sendall(msg.encode("ascii", "ignore"))
                self.sent_fifo.append((cmd, str(param).strip()))
            self.on_response(">> " + msg.replace("\r", ""))
        except Exception as e:
            self.on_status("Sendefehler: " + str(e))
            self.state = self.DISCONNECTED

    def _loop(self):
        while not self._stop:
            self._connect_evt.wait(timeout=1.0)
            if not self._want_connect:
                continue
            self._connect_evt.clear()
            self._do_session()

    def _do_session(self):
        g = self._gen
        while self._want_connect and not self._stop and g == self._gen:
            try:
                self.state = self.CONNECTING
                self.on_status("Verbinde mit %s:%d ..." % (self.ip, self.port))
                self.on_log("TCP: oeffne %s:%d ..." % (self.ip, self.port))
                s = socket.create_connection((self.ip, self.port), timeout=5)
                s.settimeout(1.0)
                self.sock = s
                self.on_log("TCP: VERBUNDEN")
                self.state = self.WAIT_LOGIN
                self.recv_buf = ""
                self.sent_fifo = []
                self.on_status("Verbunden - warte auf Login-Prompt ...")
                login_deadline = time.monotonic() + SH_LOGIN_TIMEOUT
                next_poll = time.monotonic() + SH_POLL_INTERVAL
                while self._want_connect and not self._stop and g == self._gen:
                    if self.state in (self.WAIT_LOGIN, self.WAIT_PASS) \
                       and time.monotonic() > login_deadline:
                        self._blind_login(s)
                    if self.state == self.READY and time.monotonic() > next_poll:
                        next_poll = time.monotonic() + SH_POLL_INTERVAL
                        self.send("POWR", "????")
                        self.send("ICHK", "????")
                    try:
                        data = s.recv(1024)
                        if not data:
                            break
                        self.recv_buf += data.decode("ascii", "ignore")
                        self.on_log("RX " + repr(data))
                        if self.state in (self.WAIT_LOGIN, self.WAIT_PASS):
                            self._process_login(s)
                        elif self.state == self.READY:
                            self._process_response()
                    except socket.timeout:
                        continue
                    except OSError:
                        break
            except Exception as e:
                self.on_status("FEHLER: " + str(e))
                self.on_log("FEHLER: " + str(e))
            if g != self._gen:
                return                       # neue Verbindung angefordert - die macht weiter
            self.state = self.DISCONNECTED
            self.sock = None
            if self._want_connect:
                if not self.auto_reconnect:
                    self._want_connect = False
                    self.on_status("Nicht verbunden (Auto-Reconnect aus)")
                    self.on_log("Stop - Auto-Reconnect ist aus")
                    break
                self.on_status("Reconnect in 5s ...")
                self.on_log("Verbindung zu - Reconnect in 5s")
                for _ in range(50):
                    if not self._want_connect or g != self._gen:
                        break
                    time.sleep(0.1)

    def _process_login(self, s):
        low = self.recv_buf.lower()
        if self.state == self.WAIT_LOGIN and "login" in low:
            self.on_status(">> Login: " + self.user)
            s.sendall((self.user + "\r\n").encode())
            self.state = self.WAIT_PASS
            self.recv_buf = ""
        elif self.state == self.WAIT_PASS and "pass" in low:
            self.on_status(">> Passwort gesendet")
            s.sendall((self.pwd + "\r\n").encode())
            self.recv_buf = ""
            self._set_ready("Prompt-Login")

    def _blind_login(self, s):
        try:
            self.on_status("Login-Timeout - sende Credentials blind ...")
            s.sendall((self.user + "\r\n").encode())
            time.sleep(0.5)
            s.sendall((self.pwd + "\r\n").encode())
            self.recv_buf = ""
            self._set_ready("Blind-Login")
        except Exception as e:
            self.on_status("Blind-Login-Fehler: " + str(e))

    def _set_ready(self, method):
        self.state = self.READY
        self.recv_buf = ""
        self.on_status("Bereit [%s] - %s:%d" % (method, self.ip, self.port))
        if self.on_ready:
            try:
                self.on_ready()
            except Exception:
                pass

    def _process_response(self):
        while True:
            nl = self.recv_buf.find("\n")
            cr = self.recv_buf.find("\r")
            cut = -1
            if nl >= 0 and cr >= 0:
                cut = min(nl, cr)
            elif nl >= 0:
                cut = nl
            elif cr >= 0:
                cut = cr
            if cut < 0:
                break
            line = self.recv_buf[:cut].strip()
            self.recv_buf = self.recv_buf[cut + 1:]
            if line:
                self.on_response("<< " + line)
                self._parse_line(line)

    def _parse_line(self, t):
        if t in ("OK", "ERR"):
            if self.sent_fifo:
                self.sent_fifo.pop(0)
            return
        if not self.sent_fifo:
            return
        cmd, p = self.sent_fifo.pop(0)
        digits = "".join(ch for ch in t if ch.isdigit() or ch == ".")
        if cmd == "POWR":
            self.on_field("power", digits.startswith("1"))
        elif cmd == "ICHK":
            self.on_field("input", t)
        elif cmd == "TLTT":
            self.on_field("lamp%s_h" % p, digits + " h")
        elif cmd == "TLTL":
            self.on_field("lamp%s_l" % p, digits + " %")
        elif cmd == "TFRQ":
            unit = " kHz" if p == "1" else " Hz"
            self.on_field("freq%s" % p, digits + unit)
        elif cmd == "TNAM":
            self.on_field("model", t)
        elif cmd == "SNRD":
            self.on_field("serial", t)
        elif cmd in self.query_cb:
            num = t.replace("%", "").replace("+", "").strip()
            try:
                self.query_cb[cmd](int(round(float(num))))
            except Exception:
                pass


class BeamerModule(ttk.Frame):
    """Layer: Sharp XG-PH50X. Eigene Verbindung, settings.ini, alle Reiter."""

    def __init__(self, parent):
        super().__init__(parent)
        self._build_style()
        self.ini_path = os.path.join(_base_dir(), "settings.ini")
        self.client = SharpClient(self._status, self._response, self._field)
        self.client.on_ready = lambda: self.ui_q.put(("ready", None))
        self.client.on_log = lambda t: self.ui_q.put(("log", t))
        self.query_cmds = []
        self.ui_q = queue.Queue()

        self._build_topbar()
        self._build_tabs()
        self._build_statusbar()
        self.after(100, self._drain_ui)

    def _build_style(self):
        st = ttk.Style(self)
        # Nur benannte Styles definieren (nicht die globalen ueberschreiben,
        # damit die anderen Layer unveraendert bleiben).
        # v1.9.1: Farben kommen aus dem Apple-Stil (keine Ueberschreibung mehr)
        st.configure("Dim.TLabel", foreground="#8E8E93")

    def _build_topbar(self):
        bar = ttk.Frame(self, padding=(10, 8))
        bar.pack(fill="x")
        cfg = configparser.ConfigParser()
        ip, port, user, pwd = SH_DEF_IP, str(SH_DEF_PORT), SH_DEF_USER, SH_DEF_PASS
        try:
            if os.path.exists(self.ini_path):
                cfg.read(self.ini_path, encoding="utf-8")
                ip = cfg.get("conn", "ip", fallback=SH_DEF_IP)
                port = cfg.get("conn", "port", fallback=str(SH_DEF_PORT))
                user = cfg.get("conn", "user", fallback=SH_DEF_USER)
                pwd = cfg.get("conn", "pass", fallback=SH_DEF_PASS)
        except Exception:
            pass
        self.v_ip = tk.StringVar(value=ip)
        self.v_port = tk.StringVar(value=port)
        self.v_user = tk.StringVar(value=user)
        self.v_pass = tk.StringVar(value=pwd)

        ttk.Label(bar, text="IP").pack(side="left")
        e_ip = ttk.Entry(bar, textvariable=self.v_ip, width=14)
        e_ip.pack(side="left", padx=(4, 10))
        ttk.Label(bar, text="Port").pack(side="left")
        e_port = ttk.Entry(bar, textvariable=self.v_port, width=7)
        e_port.pack(side="left", padx=(4, 10))
        ttk.Label(bar, text="User").pack(side="left")
        e_user = ttk.Entry(bar, textvariable=self.v_user, width=10)
        e_user.pack(side="left", padx=(4, 10))
        ttk.Label(bar, text="Pass").pack(side="left")
        e_pass = ttk.Entry(bar, textvariable=self.v_pass, width=10, show="*")
        e_pass.pack(side="left", padx=(4, 10))
        self._aw = watch_addr(self, [e_ip, e_port], self.addr_reload, [e_user, e_pass], name="Beamer")
        bar = ttk.Frame(self, padding=(10, 0, 10, 8))   # v1.7.9: zweite Zeile
        bar.pack(fill="x")
        ttk.Button(bar, text="Verbinden", style="Accent.TButton",
                   command=self._connect).pack(side="left", padx=4)
        ttk.Button(bar, text="Trennen", style="Danger.TButton",
                   command=self.client.disconnect).pack(side="left", padx=4)
        self.v_auto = tk.BooleanVar(value=False)
        ttk.Checkbutton(bar, text="Auto-Reconnect", variable=self.v_auto,
                        command=self._apply_auto).pack(side="left", padx=8)
        self.led = tk.Canvas(bar, width=14, height=14, highlightthickness=0)
        self.led_dot = self.led.create_oval(2, 2, 12, 12, fill="#3A3A3C", outline="")
        self.led.pack(side="right")
        self.lbl_power = ttk.Label(bar, text="Power: ?", style="Dim.TLabel")
        self.lbl_power.pack(side="right", padx=8)

    def _build_tabs(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=(0, 6))
        self._tab_power(nb)
        self._tab_audio(nb)
        self._tab_image(nb)
        self._tab_optics(nb)
        self._tab_sync_mem(nb)
        self._tab_picparams(nb)
        self._tab_cms(nb)
        self._tab_lamp_system(nb)
        self._tab_video_info(nb)
        self._tab_terminal(nb)

    def _grid(self, parent):
        f = ttk.Frame(parent, padding=10)
        f.pack(fill="both", expand=True)
        return f

    def _btn(self, parent, text, cmd, param, r, c, w=14, style=None, cs=1):
        b = ttk.Button(parent, text=text, command=lambda: self.client.send(cmd, param))
        if style:
            b.configure(style=style)
        if w != 14:
            b.configure(width=w)        # v1.7.9: schmale Tasten (z.B. Speicher 1-7)
        b.grid(row=r, column=c, columnspan=cs, padx=4, pady=4, sticky="ew")
        return b

    def _lf(self, parent, title, r, c, cs=1):
        lf = ttk.Labelframe(parent, text=title, padding=8)
        lf.grid(row=r, column=c, columnspan=cs, padx=6, pady=6, sticky="nsew")
        return lf

    def _knob(self, parent, label, cmd, lo, hi, r, step=2):
        ttk.Label(parent, text=label, style="Dim.TLabel").grid(row=r, column=0, sticky="w", padx=4)
        val = tk.IntVar(value=0)
        ttk.Label(parent, textvariable=val, width=5).grid(row=r, column=4, padx=4)

        def emit():
            self.client.send(cmd, self.client.P(val.get(), lo, hi))

        def setv(v):
            v = max(lo, min(hi, v))
            val.set(v); emit()

        def _rb_apply(v):
            try:
                val.set(v)
                sc.set(v)
            except Exception:
                pass          # Regler inzwischen neu aufgebaut

        def readback(v):
            # v1.8.0: kommt aus dem Socket-Thread -> nur ueber die UI-Queue an Tk
            v = max(lo, min(hi, v))
            self.ui_q.put(("call", lambda v=v: _rb_apply(v)))
        self.client.register_query(cmd, readback)
        if cmd not in self.query_cmds:
            self.query_cmds.append(cmd)

        ttk.Button(parent, text="-", width=3, command=lambda: setv(val.get() - step)).grid(row=r, column=1, padx=2)
        sc = ttk.Scale(parent, from_=lo, to=hi, orient="horizontal",
                       command=lambda v: val.set(int(float(v))))
        sc.grid(row=r, column=2, sticky="ew", padx=4)
        sc.bind("<ButtonRelease-1>", lambda e: emit())
        parent.columnconfigure(2, weight=1)
        ttk.Button(parent, text="+", width=3, command=lambda: setv(val.get() + step)).grid(row=r, column=3, padx=2)

    def _tab_power(self, nb):
        f = self._grid(f := ttk.Frame(nb)); nb.add(f.master, text="Power / Eingang")
        for i in range(4):
            f.columnconfigure(i, weight=1)
        s = self._lf(f, "STATUS", 0, 0, cs=2)
        self.main_led = tk.Canvas(s, width=26, height=26, highlightthickness=0)
        self.main_led_dot = self.main_led.create_oval(3, 3, 23, 23, fill="#3A3A3C", outline="#283341")
        self.main_led.grid(row=0, column=0, rowspan=2, padx=(4, 12), pady=4)
        self.lbl_main_power = ttk.Label(s, text="Geraet: ?", font=("Segoe UI", 12, "bold"))
        self.lbl_main_power.grid(row=0, column=1, sticky="w")
        self.lbl_main_input = ttk.Label(s, text="Eingang: -", style="Dim.TLabel")
        self.lbl_main_input.grid(row=1, column=1, sticky="w")
        s.columnconfigure(1, weight=1)

        p = self._lf(f, "POWER", 1, 0, cs=2)
        self._btn(p, "Ein  (POWR 1)", "POWR", "   1", 0, 0, style="Accent.TButton")
        self._btn(p, "Aus  (POWR 0)", "POWR", "   0", 0, 1, style="Danger.TButton")
        self._btn(p, "Status abfragen", "POWR", "????", 0, 2)
        for i in range(3):
            p.columnconfigure(i, weight=1)

        e = self._lf(f, "EINGANG", 2, 0, cs=2)
        names = [("RGB 1", "IRGB", "   1"), ("RGB 2", "IRGB", "   2"),
                 ("DVI", "IRGB", "   3"), ("Video 1", "IVED", "   1"),
                 ("Video 2", "IVED", "   2"), ("Aktiv abfragen", "ICHK", "????")]
        for i, (t, cm, pa) in enumerate(names):
            self._btn(e, t, cm, pa, i // 3, i % 3)
        for i in range(3):
            e.columnconfigure(i, weight=1)

        b = self._lf(f, "BILD ALLGEMEIN", 3, 0, cs=2)
        rows = [
            ("Freeze An", "FREZ", "   1"), ("Freeze Aus", "FREZ", "   0"),
            ("Black An", "IMBK", "   1"), ("Black Aus", "IMBK", "   0"),
            ("OSD Normal", "IMDI", "   0"), ("OSD Level A", "IMDI", "   1"),
            ("OSD Level B", "IMDI", "   2"),
            ("PIP Aus", "PINP", "   0"), ("PIP u.rechts", "PINP", "   1"),
            ("PIP u.links", "PINP", "   2"), ("PIP o.rechts", "PINP", "   3"),
            ("PIP o.links", "PINP", "   4"),
        ]
        for i, (t, cm, pa) in enumerate(rows):
            self._btn(b, t, cm, pa, i // 4, i % 4)
        for i in range(4):
            b.columnconfigure(i, weight=1)

    def _tab_audio(self, nb):
        f = self._grid(f := ttk.Frame(nb)); nb.add(f.master, text="Audio")
        f.columnconfigure(0, weight=1)
        k = self._lf(f, "PEGEL / KLANG", 0, 0)
        self._knob(k, "Lautstaerke", "VOLA", 0, 60, 0)
        self._knob(k, "Balance", "AABL", -30, 30, 1)
        self._knob(k, "Hoehen", "AATE", -30, 30, 2)
        self._knob(k, "Bass", "AABA", -30, 30, 3)
        b = self._lf(f, "AUDIO-SCHALTER", 1, 0)
        rows = [("Mute An", "MUTE", "   1"), ("Mute Aus", "MUTE", "   0"),
                ("Speaker An", "ASPK", "   1"), ("Speaker Aus", "ASPK", "   0"),
                ("Audio Out Fix", "AOUT", "   0"), ("Audio Out Var", "AOUT", "   1"),
                ("Audio Reset", "AARE", "   1")]
        for i, (t, cm, pa) in enumerate(rows):
            self._btn(b, t, cm, pa, i // 4, i % 4)
        for i in range(4):
            b.columnconfigure(i, weight=1)

    def _tab_image(self, nb):
        f = self._grid(f := ttk.Frame(nb)); nb.add(f.master, text="Bild")
        f.columnconfigure(0, weight=1)
        bg = self._lf(f, "HINTERGRUND", 0, 0)
        rows = [("Logo", "IMBG", "   1"), ("Custom", "IMBG", "   2"),
                ("Blau", "IMBG", "   3"), ("Kein", "IMBG", "   4")]
        for i, (t, cm, pa) in enumerate(rows):
            self._btn(bg, t, cm, pa, 0, i)
        for i in range(4):
            bg.columnconfigure(i, weight=1)
        su = self._lf(f, "STARTLOGO", 1, 0)
        rows = [("Logo", "IMSI", "   1"), ("Custom", "IMSI", "   2"), ("Kein", "IMSI", "   3")]
        for i, (t, cm, pa) in enumerate(rows):
            self._btn(su, t, cm, pa, 0, i)
        for i in range(3):
            su.columnconfigure(i, weight=1)

    def _tab_optics(self, nb):
        f = self._grid(f := ttk.Frame(nb)); nb.add(f.master, text="Optik / Geometrie")
        f.columnconfigure(0, weight=1)
        o = self._lf(f, "OPTIK (LENS)", 0, 0)
        self._knob(o, "Zoom", "LNZO", -255, 255, 0)
        self._knob(o, "Fokus", "LNFO", -255, 255, 1)
        self._knob(o, "Shift V", "LNUD", -800, 800, 2)
        self._knob(o, "Shift H", "LNLR", -800, 800, 3)
        self._knob(o, "Digital-Shift", "LNDS", -96, 96, 4)
        self._btn(o, "Lens Reset", "LNRS", "   1", 5, 0, cs=5)
        ky = self._lf(f, "KEYSTONE", 1, 0)
        self._knob(ky, "Keystone V", "KEYV", -60, 60, 0)
        self._knob(ky, "Keystone H", "KEYH", -60, 60, 1)

    def _tab_sync_mem(self, nb):
        f = self._grid(f := ttk.Frame(nb)); nb.add(f.master, text="Fine Sync / Memory")
        f.columnconfigure(0, weight=1)
        s = self._lf(f, "FINE SYNC", 0, 0)
        self._knob(s, "H-Position", "IAHP", -150, 150, 0)
        self._knob(s, "V-Position", "IAVP", -60, 60, 1)
        self._knob(s, "Clock", "INCL", -150, 150, 2)
        self._knob(s, "Phase", "INPH", -60, 60, 3)
        self._knob(s, "Image Resize", "IMRS", -30, 30, 4)
        bb = ttk.Frame(s); bb.grid(row=5, column=0, columnspan=5, sticky="ew", pady=(6, 0))
        for i, (t, cm, pa) in enumerate(
            [("AutoSync Aus", "AADJ", "   0"), ("AutoSync Normal", "AADJ", "   1"),
             ("AutoSync Schnell", "AADJ", "   2"), ("AutoSync Start", "ADJS", "   1"),
             ("Fine-Sync Reset", "IARE", "   1")]):
            ttk.Button(bb, text=t, command=lambda c=cm, p=pa: self.client.send(c, p)).grid(
                row=i // 3, column=i % 3, padx=3, pady=2, sticky="ew")
            bb.columnconfigure(i % 3, weight=1)
        m = self._lf(f, "EINSTELLUNGSSPEICHER", 1, 0)
        ttk.Label(m, text="Speichern", style="Dim.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(m, text="Laden", style="Dim.TLabel").grid(row=1, column=0, sticky="w")
        for i in range(1, 8):
            self._btn(m, str(i), "MEMS", "   %d" % i, 0, i, w=4)
            self._btn(m, str(i), "MEML", "   %d" % i, 1, i, w=4)
        for i in range(8):
            m.columnconfigure(i, weight=1)

    def _tab_picparams(self, nb):
        f = self._grid(f := ttk.Frame(nb)); nb.add(f.master, text="Bildparameter")
        f.columnconfigure(0, weight=1)
        sel = ttk.Frame(f); sel.pack(fill="x", pady=(0, 6))
        ttk.Label(sel, text="Eingang:", style="Dim.TLabel").pack(side="left", padx=(0, 6))
        self.pp_input = tk.IntVar(value=1)
        for i, nm in enumerate(["RGB1", "RGB2", "DVI", "Video1", "Video2"], start=1):
            ttk.Radiobutton(sel, text=nm, value=i, variable=self.pp_input,
                            command=self._pp_rebuild).pack(side="left", padx=4)
        self.pp_body = ttk.Frame(f)
        self.pp_body.pack(fill="both", expand=True)
        self._pp_rebuild()

    def _pp_rebuild(self):
        for w in self.pp_body.winfo_children():
            w.destroy()
        idx = self.pp_input.get()
        i = idx - 1
        pfx = SH_IN_PFX[i]
        body = self.pp_body
        for col in range(4):
            body.columnconfigure(col, weight=1)
        k = ttk.Labelframe(body, text="Bildwerte", padding=8)
        k.grid(row=0, column=0, columnspan=4, sticky="ew", padx=6, pady=6)
        ranges = {"contrast": (-30, 30), "bright": (-30, 30), "color": (-30, 30),
                  "tint": (-30, 30), "red": (-30, 30), "green": (-30, 30),
                  "blue": (-30, 30), "sharp": (-30, 30), "bright_boost": (0, 10)}
        labels = {"contrast": "Kontrast", "bright": "Helligkeit", "color": "Farbe",
                  "tint": "Farbton", "red": "Rot", "green": "Gruen",
                  "blue": "Blau", "sharp": "Schaerfe", "bright_boost": "Bright-Boost"}
        r = 0
        for key in ["contrast", "bright", "color", "tint", "red",
                    "green", "blue", "sharp", "bright_boost"]:
            lo, hi = ranges[key]
            self._knob(k, labels[key], SH_IN_CMD[key][i], lo, hi, r)
            r += 1

        def grp(title, suffix, items, row, col, cs=1):
            lf = ttk.Labelframe(body, text=title, padding=8)
            lf.grid(row=row, column=col, columnspan=cs, sticky="nsew", padx=6, pady=6)
            for j, (t, pa) in enumerate(items):
                ttk.Button(lf, text=t,
                           command=lambda c=pfx + suffix, p=pa: self.client.send(c, p)).grid(
                    row=j // 2, column=j % 2, padx=3, pady=3, sticky="ew")
            for cc in range(2):
                lf.columnconfigure(cc, weight=1)

        grp("Bildmodus", "PS",
            [("Standard", "   0"), ("Praesentation", "   1"), ("Kino", "   2"), ("Custom", "   3")], 1, 0, cs=2)
        grp("Farbtemperatur", "CT",
            [("4500K", " 045"), ("5500K", " 055"), ("6500K", " 065"),
             ("7500K", " 075"), ("8500K", " 085"), ("9300K", " 093"),
             ("10500K", " 105")], 1, 2, cs=2)
        if idx != 3:
            grp("Progressive", "IP",
                [("2D", "   0"), ("3D", "   1"), ("Film", "   2")], 2, 0, cs=2)
        grp("Rauschred. (DNR)", "NR",
            [("Aus", "   0"), ("1", "   1"), ("2", "   2"), ("3", "   3")], 2, 2, cs=2)

        rs_suffix = "SR"
        if idx == 4:
            rs_pfx, rs_suffix = "RA", "SV"
        elif idx == 5:
            rs_pfx, rs_suffix = "RB", "SV"
        else:
            rs_pfx = pfx
        rs_items = [("Normal", "   0"), ("Stretch", "   1"),
                    ("Dot-by-Dot", "   2"), ("Smart", "   3")]
        if idx in (1, 2, 3):
            rs_items.append(("Full", "   4"))
        lf = ttk.Labelframe(body, text="Resize", padding=8)
        lf.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=6, pady=6)
        for j, (t, pa) in enumerate(rs_items):
            ttk.Button(lf, text=t,
                       command=lambda c=rs_pfx + rs_suffix, p=pa: self.client.send(c, p)).grid(
                row=j // 2, column=j % 2, padx=3, pady=3, sticky="ew")
        for cc in range(2):
            lf.columnconfigure(cc, weight=1)

        sig = ttk.Labelframe(body, text="Signaltyp", padding=8)
        sig.grid(row=3, column=2, columnspan=2, sticky="nsew", padx=6, pady=6)
        if idx in (1, 2):
            sigcmd = "IASI" if idx == 1 else "IBSI"
            sig_items = [("Auto", "   0"), ("RGB", "   1"), ("Component", "   2")]
        elif idx == 3:
            sigcmd = "ICSI"
            sig_items = [("DPC RGB", "   3"), ("DPC Comp", "   4"),
                         ("DVid RGB", "   5"), ("DVid Comp", "   6")]
        else:
            sigcmd = None
            sig_items = []
        if sigcmd:
            for j, (t, pa) in enumerate(sig_items):
                ttk.Button(sig, text=t,
                           command=lambda c=sigcmd, p=pa: self.client.send(c, p)).grid(
                    row=j // 2, column=j % 2, padx=3, pady=2, sticky="ew")
                sig.columnconfigure(j % 2, weight=1)
        else:
            ttk.Label(sig, text="(kein Signaltyp fuer diesen Eingang)",
                      style="Dim.TLabel").grid(row=0, column=0, sticky="w")

        rst = ttk.Frame(body); rst.grid(row=4, column=0, columnspan=4, sticky="ew", padx=6, pady=6)
        ttk.Button(rst, text="Bildwerte zuruecksetzen (Adj Reset)",
                   command=lambda c=pfx + "RE": self.client.send(c, "   1")).pack(fill="x")

    def _tab_cms(self, nb):
        f = self._grid(f := ttk.Frame(nb)); nb.add(f.master, text="C.M.S.")
        f.columnconfigure(0, weight=1)
        mode = self._lf(f, "CMS-MODUS JE EINGANG", 0, 0)
        rgb = [("1", "CSRA"), ("2", "CSRB"), ("3", "CSRC")]
        vid = [("4", "CSVA"), ("5", "CSVB")]
        row = 0
        for n, cmd in rgb:
            ttk.Label(mode, text="Eing. " + n, style="Dim.TLabel").grid(row=row, column=0, sticky="w", padx=4)
            for j, (t, pa) in enumerate(
                [("Standard", "  00"), ("sRGB", "  01"),
                 ("Custom1", "  11"), ("Custom2", "  12"), ("Custom3", "  13")]):
                ttk.Button(mode, text=t, width=9, command=lambda c=cmd, p=pa: self.client.send(c, p)).grid(
                    row=row, column=j + 1, padx=3, pady=3, sticky="ew")
            row += 1
        for n, cmd in vid:
            ttk.Label(mode, text="Eing. " + n, style="Dim.TLabel").grid(row=row, column=0, sticky="w", padx=4)
            for j, (t, pa) in enumerate(
                [("Standard", "  00"), ("Custom1", "  11"),
                 ("Custom2", "  12"), ("Custom3", "  13")]):
                ttk.Button(mode, text=t, width=9, command=lambda c=cmd, p=pa: self.client.send(c, p)).grid(
                    row=row, column=j + 1, padx=3, pady=3, sticky="ew")
            row += 1
        for cc in range(6):
            mode.columnconfigure(cc, weight=1)
        tg = self._lf(f, "ZIELFARBE", 1, 0)
        for j, (t, pa) in enumerate(
            [("Rot", "   1"), ("Gelb", "   2"), ("Gruen", "   3"),
             ("Cyan", "   4"), ("Blau", "   5"), ("Magenta", "   6")]):
            ttk.Button(tg, text=t, command=lambda p=pa: self.client.send("CMTG", p)).grid(
                row=j // 3, column=j % 3, padx=3, pady=2, sticky="ew")
            tg.columnconfigure(j % 3, weight=1)
        adj = self._lf(f, "ANPASSUNG", 2, 0)
        self._knob(adj, "Helligkeit", "CMSL", -30, 30, 0)
        self._knob(adj, "Saettigung", "CMSC", -30, 30, 1)
        self._knob(adj, "Farbton", "CMSH", -30, 30, 2)
        bb = ttk.Frame(adj); bb.grid(row=3, column=0, columnspan=5, sticky="ew", pady=(6, 0))
        ttk.Button(bb, text="Reset Farbe", command=lambda: self.client.send("CMRE", "   0")).grid(row=0, column=0, padx=3, sticky="ew")
        ttk.Button(bb, text="Reset Alle", command=lambda: self.client.send("CMRE", "   1")).grid(row=0, column=1, padx=3, sticky="ew")
        bb.columnconfigure(0, weight=1); bb.columnconfigure(1, weight=1)

    def _tab_lamp_system(self, nb):
        f = self._grid(f := ttk.Frame(nb)); nb.add(f.master, text="Lampe / System")
        for i in range(2):
            f.columnconfigure(i, weight=1)
        la = self._lf(f, "LAMPE ABFRAGEN", 0, 0)
        q = [("Lampe1 Status", "TLPS", "   1"), ("Lampe2 Status", "TLPS", "   2"),
             ("Lampe1 Stunden", "TLTT", "   1"), ("Lampe2 Stunden", "TLTT", "   2"),
             ("Lampe1 Leben", "TLTL", "   1"), ("Lampe2 Leben", "TLTL", "   2"),
             ("Aktive Lampe", "TLPN", "????"), ("Lampen-Power", "TPOW", "????")]
        for i, (t, cm, pa) in enumerate(q):
            self._btn(la, t, cm, pa, i // 2, i % 2)
        for i in range(2):
            la.columnconfigure(i, weight=1)
        lm = self._lf(f, "LAMPENMODUS", 0, 1)
        for i, (t, pa) in enumerate(
            [("Beide", "   0"), ("Lampe 1", "   1"), ("Lampe 2", "   2"), ("Equal", "   3")]):
            self._btn(lm, t, "LPMD", pa, i // 2, i % 2)
        for i in range(2):
            lm.columnconfigure(i, weight=1)
        sy = self._lf(f, "SYSTEM", 1, 0, cs=2)
        rows = [
            ("Eco Standard", "THMD", "   0"), ("Eco Eco", "THMD", "   1"),
            ("Auto-Off Aus", "APOW", "   0"), ("Auto-Off An", "APOW", "   1"),
            ("Reverse Aus", "IMRE", "   0"), ("Reverse An", "IMRE", "   1"),
            ("Invert Aus", "IMIN", "   0"), ("Invert An", "IMIN", "   1"),
            ("Stack Normal", "STAK", "   0"), ("Stack Master", "STAK", "   1"),
            ("Stack Slave", "STAK", "   2"),
            ("Keylock Normal", "KEYL", "   0"), ("Keylock A", "KEYL", "   1"),
            ("Keylock B", "KEYL", "   2"),
            ("Monitor-Out Aus", "MOUT", "   0"), ("Monitor-Out An", "MOUT", "   1"),
        ]
        for i, (t, cm, pa) in enumerate(rows):
            self._btn(sy, t, cm, pa, i // 4, i % 4)
        for i in range(4):
            sy.columnconfigure(i, weight=1)

    def _tab_video_info(self, nb):
        f = self._grid(f := ttk.Frame(nb)); nb.add(f.master, text="Video / Sprache / Info")
        f.columnconfigure(0, weight=1)
        vs = self._lf(f, "VIDEO-SYSTEM", 0, 0)
        for i, (t, pa) in enumerate(
            [("Auto", "   0"), ("PAL", "   1"), ("SECAM", "   2"),
             ("NTSC4.43", "   3"), ("NTSC3.58", "   4"),
             ("PAL-M", "   5"), ("PAL-N", "   6")]):
            self._btn(vs, t, "MESY", pa, i // 4, i % 4)
        for i in range(4):
            vs.columnconfigure(i, weight=1)
        ln = self._lf(f, "OSD-SPRACHE", 1, 0)
        for i, (t, pa) in enumerate(
            [("English", "   1"), ("Deutsch", "   2"), ("Espanol", "   3"),
             ("Nederlands", "   4"), ("Francais", "   5"), ("Italiano", "   6"),
             ("Svenska", "   7"), ("Portugues", "   9")]):
            self._btn(ln, t, "MELA", pa, i // 4, i % 4)
        for i in range(4):
            ln.columnconfigure(i, weight=1)
        nf = self._lf(f, "GERAETEINFO", 2, 0)
        self._btn(nf, "Modell", "TNAM", "   1", 0, 0)
        self._btn(nf, "Seriennr.", "SNRD", "   1", 0, 1)
        self._btn(nf, "Projektorname", "PJN0", "   1", 0, 2)
        for i in range(3):
            nf.columnconfigure(i, weight=1)
        info = self._lf(f, "STATUS (aus Abfragen)", 3, 0)
        self.info_labels = {}
        for i, (key, cap) in enumerate(
            [("model", "Modell"), ("serial", "Seriennr."), ("input", "Eingang"),
             ("lamp1_h", "Lampe1 Std"), ("lamp2_h", "Lampe2 Std"),
             ("lamp1_l", "Lampe1 Leben"), ("lamp2_l", "Lampe2 Leben"),
             ("freq1", "H-Freq"), ("freq2", "V-Freq")]):
            ttk.Label(info, text=cap + ":", style="Dim.TLabel").grid(
                row=i // 3, column=(i % 3) * 2, sticky="w", padx=6, pady=3)
            lab = ttk.Label(info, text="-")
            lab.grid(row=i // 3, column=(i % 3) * 2 + 1, sticky="w", padx=6)
            self.info_labels[key] = lab

    def _tab_terminal(self, nb):
        f = ttk.Frame(nb, padding=10)
        nb.add(f, text="Terminal / Diagnose")
        f.rowconfigure(1, weight=1)
        f.columnconfigure(0, weight=1)
        top = ttk.Frame(f)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(top, text="Roh-Befehl:", style="Dim.TLabel").pack(side="left")
        self.term_in = tk.StringVar()
        ent = ttk.Entry(top, textvariable=self.term_in, width=24)
        ent.pack(side="left", padx=6)
        ent.bind("<Return>", lambda e: self._term_send())
        ttk.Button(top, text="Senden +CR", command=self._term_send).pack(side="left", padx=3)
        ttk.Button(top, text="Senden ohne CR", command=lambda: self._term_send(False)).pack(side="left", padx=3)
        ttk.Button(top, text="Log leeren", command=lambda: self.term_log.delete("1.0", "end")).pack(side="left", padx=3)
        hint = ttk.Frame(f)
        hint.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        ttk.Label(hint, style="Dim.TLabel",
                  text="Beispiele Sharp:  POWR   1   |   POWR????   |   ICHK????"
                       "      (4 Zeichen CMD + 4 Zeichen Param)").pack(side="left")
        self.term_log = ScrolledText(f, height=18, font=("Consolas", 10),
                                     relief="flat", borderwidth=0)
        self.term_log.grid(row=1, column=0, sticky="nsew")
        self.term_log.insert("end", "Terminal bereit. 'Verbinden' druecken, dann live mitlesen.\n")

    def _term_send(self, add_cr=True):
        txt = self.term_in.get()
        if txt:
            self.client.send_raw(txt, add_cr)

    def _term_append(self, line):
        if hasattr(self, "term_log"):
            self.term_log.insert("end", time.strftime("%H:%M:%S ") + line + "\n")
            # v1.9.3: auf 2000 Zeilen begrenzen (Poll alle 3 s fuellt sonst den Speicher)
            try:
                n = int(self.term_log.index("end-1c").split(".")[0])
                if n > 2000:
                    self.term_log.delete("1.0", "%d.0" % (n - 2000))
            except Exception:
                pass
            self.term_log.see("end")

    def _build_statusbar(self):
        bar = ttk.Frame(self, padding=(10, 4))
        bar.pack(fill="x", side="bottom")
        self.lbl_status = ttk.Label(bar, text="Bereit", style="Dim.TLabel")
        self.lbl_status.pack(side="left")
        self.lbl_resp = ttk.Label(bar, text="", style="Dim.TLabel")
        self.lbl_resp.pack(side="right")

    def _save_ini(self):
        cfg = configparser.ConfigParser()
        cfg["conn"] = {"ip": self.v_ip.get(), "port": self.v_port.get(),
                       "user": self.v_user.get(), "pass": self.v_pass.get()}
        try:
            with open(self.ini_path, "w", encoding="utf-8") as f:
                cfg.write(f)
        except Exception:
            pass

    def save_state(self):
        self._save_ini()

    def _query_all(self):
        for c in ["POWR", "ICHK", "TNAM", "SNRD"]:
            self.client.send(c, "????")
        for c, p in [("TLTT", "1"), ("TLTT", "2"), ("TLTL", "1"),
                     ("TLTL", "2"), ("TFRQ", "1"), ("TFRQ", "2")]:
            self.client.send(c, p)
        for c in self.query_cmds:
            self.client.send(c, "????")

    def _apply_auto(self):
        self.client.auto_reconnect = self.v_auto.get()

    def _connect(self):
        if getattr(self, "_aw", None) is not None:
            self._aw.sync()
        ip = addr_clean(self.v_ip.get())
        if ip != self.v_ip.get().strip():
            self.v_ip.set(ip)
        self._save_ini()
        self.client.auto_reconnect = self.v_auto.get()
        self.client.connect(ip, port_of(self.v_port.get(), SH_DEF_PORT),
                            self.v_user.get(), self.v_pass.get())

    # v1.11.0: neue Adresse/Zugangsdaten sofort uebernehmen (neue Sitzung)
    def addr_reload(self):
        self._connect()
        studio_toast("Beamer: verbinde mit %s:%s ..." % (addr_clean(self.v_ip.get()),
                                                       self.v_port.get().strip()))
        studio_recheck(self, 2500)

    def status_targets(self):
        ip = addr_clean(self.v_ip.get())
        return [(ip, port_of(self.v_port.get(), SH_DEF_PORT))] if ip else []

    def _status(self, t):
        self.ui_q.put(("status", t))
        self.ui_q.put(("log", "[STATUS] " + t))

    def _response(self, t):
        self.ui_q.put(("resp", t))

    def _field(self, name, value):
        self.ui_q.put(("field", (name, value)))

    def _input_name(self, raw):
        s = str(raw).strip()
        digits = "".join(ch for ch in s if ch.isdigit())
        if digits in SH_ICHK_MAP:
            return SH_ICHK_MAP[digits]
        if s in SH_ICHK_MAP:
            return SH_ICHK_MAP[s]
        return s if s else "-"

    def _drain_ui(self):
        while True:
            try:
                kind, payload = self.ui_q.get_nowait()
            except queue.Empty:
                break
            try:
                self._drain_one(kind, payload)
            except Exception as exc:
                print("[UI] Callback-Fehler in BeamerModule: %s" % exc)
        self.after(100, self._drain_ui)

    def _drain_one(self, kind, payload):
        if kind == "call":
            payload()
        elif kind == "status":
            self.lbl_status.configure(text=payload)
            ready = self.client.state == SharpClient.READY
            self.led.itemconfigure(self.led_dot, fill="#30D158" if ready else "#3A3A3C")
        elif kind == "resp":
            self.lbl_resp.configure(text=payload[:60])
            self._term_append(payload)
        elif kind == "log":
            self._term_append(payload)
        elif kind == "ready":
            self._query_all()
        elif kind == "field":
            name, value = payload
            if name == "power":
                on = bool(value)
                self.lbl_power.configure(text="Power: " + ("AN" if on else "AUS"))
                self.main_led.itemconfigure(self.main_led_dot,
                                            fill="#30D158" if on else "#3A3A3C")
                self.lbl_main_power.configure(text="Geraet: " + ("AN" if on else "AUS"))
            elif name == "input":
                txt = self._input_name(value)
                self.lbl_main_input.configure(text="Eingang: " + txt)
                if "input" in getattr(self, "info_labels", {}):
                    self.info_labels["input"].configure(text=txt)
            elif name in getattr(self, "info_labels", {}):
                self.info_labels[name].configure(text=str(value))


# ============================================================================
# ============================================================================
#  MODUL 5  -  DRUCKER  Epson WF-7830  (IPP / SNMP / RAW, aus epson_wf7830)
# ============================================================================
# ============================================================================
EP_APP_NAME = "EpsonWF7830Control"
EP_APP_TITLE = "Epson WF-7830  Netzwerk-Control"
EP_VERSION = "1.8.0"
EP_DEFAULT_IP = "192.168.1.154"

EP_HAVE_IPP = True
try:
    from pyipp import IPP  # noqa: F401
except Exception:
    EP_HAVE_IPP = False

EP_SNMP_MODE = None
try:
    from pysnmp.hlapi.v3arch.asyncio import (  # type: ignore
        get_cmd as _snmp_get_cmd, walk_cmd as _snmp_walk_cmd,
        SnmpEngine as _Eng, CommunityData as _Comm,
        UdpTransportTarget as _Udp, ContextData as _Ctx,
        ObjectType as _OT, ObjectIdentity as _OID,
    )
    EP_SNMP_MODE = "async7"
except Exception:
    try:
        from pysnmp.hlapi import (  # type: ignore
            getCmd as _snmp_get_cmd, nextCmd as _snmp_walk_cmd,
            SnmpEngine as _Eng, CommunityData as _Comm,
            UdpTransportTarget as _Udp, ContextData as _Ctx,
            ObjectType as _OT, ObjectIdentity as _OID,
        )
        EP_SNMP_MODE = "sync4"
    except Exception:
        EP_SNMP_MODE = None
EP_HAVE_SNMP = EP_SNMP_MODE is not None

# SNMP SET (fuer Switch-Management) - gleiche Mode-Logik wie oben.
_snmp_set_cmd = None
_SnmpInt = None
try:
    from pysnmp.hlapi.v3arch.asyncio import set_cmd as _snmp_set_cmd  # type: ignore
    from pysnmp.proto.rfc1902 import Integer as _SnmpInt  # type: ignore
except Exception:
    try:
        from pysnmp.hlapi import setCmd as _snmp_set_cmd  # type: ignore
        from pysnmp.proto.rfc1902 import Integer as _SnmpInt  # type: ignore
    except Exception:
        _snmp_set_cmd = None
        _SnmpInt = None

EP_HAVE_HTTP = True
try:
    import requests as _ep_requests
    from requests.auth import HTTPDigestAuth as _EP_HTTPDigestAuth
    try:
        import urllib3
        urllib3.disable_warnings()
    except Exception:
        pass
except Exception:
    EP_HAVE_HTTP = False

EP_OID = {
    "sysDescr":        "1.3.6.1.2.1.1.1.0",
    "sysName":         "1.3.6.1.2.1.1.5.0",
    "sysUpTime":       "1.3.6.1.2.1.1.3.0",
    "prtName":         "1.3.6.1.2.1.43.5.1.1.16.1",
    "prtSerial":       "1.3.6.1.2.1.43.5.1.1.17.1",
    "hrPrinterStatus": "1.3.6.1.2.1.25.3.5.1.1.1",
    "hrPrinterError":  "1.3.6.1.2.1.25.3.5.1.2.1",
    "lifeCount":       "1.3.6.1.2.1.43.10.2.1.4.1.1",
}
EP_OID_WALK = {
    "supDesc": "1.3.6.1.2.1.43.11.1.1.6.1",
    "supMax":  "1.3.6.1.2.1.43.11.1.1.8.1",
    "supLvl":  "1.3.6.1.2.1.43.11.1.1.9.1",
}
EP_SCAN_PORTS = [
    (80,   "HTTP / Web Config"),
    (443,  "HTTPS / Web Config"),
    (515,  "LPR"),
    (631,  "IPP / IPPS"),
    (9100, "RAW / ESC-P-R"),
    (3289, "ENPC (Epson)"),
]
EP_COLOR_MAP = {
    "black": "#222222", "schwarz": "#222222", "bk": "#222222", "k": "#222222",
    "cyan": "#12B6D6", "c": "#12B6D6",
    "magenta": "#D6329B", "m": "#D6329B",
    "yellow": "#FFD60A", "y": "#FFD60A", "gelb": "#FFD60A",
    "light": "#9AA6B2", "gray": "#9AA6B2", "grey": "#9AA6B2",
}


def ep_config_dir():
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(
            os.path.expanduser("~"), ".config")
    d = os.path.join(base, EP_APP_NAME)
    try:
        os.makedirs(d, exist_ok=True)
    except Exception:
        pass
    return d


def ep_config_path():
    return os.path.join(ep_config_dir(), "config.json")


EP_DEFAULT_CONFIG = {
    "ip": EP_DEFAULT_IP,
    "snmp_community": "public",
    "ipp_base_path": "/ipp/print",
    "ipp_tls": False,
    "webcfg_scheme": "http",
    "admin_password": "",
    "admin_user": "",
    "firmware_updater_path": "",
    "timeout": 3,
    "ink_warn_pct": 15,
    "maint_transport": "auto",
}


def ep_load_config():
    cfg = dict(EP_DEFAULT_CONFIG)
    try:
        with open(ep_config_path(), "r", encoding="utf-8") as f:
            cfg.update(json.load(f))
    except Exception:
        pass
    return cfg


def ep_save_config(cfg):
    try:
        with open(ep_config_path(), "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
        return True
    except Exception:
        return False


def ep_tcp_open(ip, port, timeout=2.0):
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return True
    except Exception:
        return False


def ep_raw_send(ip, data_bytes, port=9100, timeout=5.0):
    try:
        with socket.create_connection((ip, port), timeout=timeout) as s:
            s.sendall(data_bytes)
        return True, "%d Bytes an %s:%d gesendet." % (len(data_bytes), ip, port)
    except Exception as e:
        return False, "Fehler: %s" % e


def ep_http_request(base_url, method, path, body=None, auth_mode="none",
                    username="", password="", session=None, timeout=8):
    if not EP_HAVE_HTTP:
        return {"error": "Modul 'requests' nicht installiert"}
    url = base_url.rstrip("/") + "/" + str(path).lstrip("/")
    auth = None
    if auth_mode == "basic":
        auth = (username, password)
    elif auth_mode == "digest":
        auth = _EP_HTTPDigestAuth(username, password)
    caller = session if session is not None else _ep_requests
    try:
        headers = {}
        data = None
        if body:
            data = body.encode("utf-8") if isinstance(body, str) else body
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        r = caller.request(method.upper(), url, data=data, headers=headers,
                           auth=auth, timeout=timeout, verify=False,
                           allow_redirects=True)
        return {"status": r.status_code, "reason": r.reason,
                "headers": dict(r.headers), "body": r.text[:8000], "url": r.url}
    except Exception as e:
        return {"error": str(e)}


# ---------------------------------------------------------------------------
#  Web-Config Admin-Anmeldung (v1.7.7)
#  Epson dokumentiert keine Login-API und der Seitenaufbau ist firmware-
#  abhaengig. Daher wie ein Browser: Startseite laden, Frames und Links mit
#  "login/admin/password" folgen, das Formular mit Passwortfeld suchen und
#  mit allen versteckten Feldern + Admin-Passwort absenden. Session-Cookies
#  bleiben in der requests.Session (fuer Web-Konsole wiederverwendet).
# ---------------------------------------------------------------------------
from html.parser import HTMLParser as _HTMLParser
from urllib.parse import urljoin as _urljoin
from urllib.parse import urlsplit as _urlsplit


def ep_scheme(cfg):
    """v1.8.2: Schema aus den Einstellungen normalisieren ('http://', 'HTTPS:' -> 'https')."""
    v = str(cfg.get("webcfg_scheme", "http") or "http").strip().lower()
    v = v.split(":", 1)[0].strip("/ ")
    return "https" if v == "https" else "http"


def ep_host(text):
    """v1.8.2: IP/Hostname aus einer Eingabe holen ('https://1.2.3.4/PRES...' -> '1.2.3.4')."""
    t = str(text or "").strip()
    if "://" in t:
        t = t.split("://", 1)[1]
    t = t.split("/", 1)[0].split("?", 1)[0].strip()
    if t.count(":") == 1:
        t = t.split(":", 1)[0]
    return t


def _ep_same_host(full, base):
    """v1.8.0: Crawl nur auf dem Drucker selbst (Passwort nie an fremde Hosts)."""
    try:
        a, b = _urlsplit(full), _urlsplit(base)
        return (a.scheme in ("http", "https") and a.hostname is not None
                and a.hostname == b.hostname)
    except Exception:
        return False


class _EpFormScan(_HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.forms = []
        self.links = []
        self._cur = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "form":
            self._cur = {"action": a.get("action", ""), "method": (a.get("method") or "get").lower(),
                         "inputs": []}
            self.forms.append(self._cur)
        elif t in ("input", "button") and self._cur is not None:
            self._cur["inputs"].append({"type": (a.get("type") or
                                                 ("submit" if t == "button" else "text")).lower(),
                                        "name": a.get("name", ""), "value": a.get("value", "")})
        elif t in ("a", "frame", "iframe"):
            href = a.get("href") or a.get("src") or ""
            if href and not href.lower().startswith(("javascript:", "mailto:", "#")):
                self.links.append((t, href, a.get("title", "")))

    def handle_endtag(self, tag):
        if tag.lower() == "form":
            self._cur = None


def _ep_has_pw_form(html):
    sc = _EpFormScan()
    try:
        sc.feed(html or "")
    except Exception:
        pass
    return any(any(i["type"] == "password" for i in f["inputs"]) for f in sc.forms), sc


# Bekannte Web-Config-Seiten (Epson, EWS/"PRESENTATION"-Oberflaeche)
EP_WC_LOGIN_PATHS = (
    "/PRESENTATION/ADVANCED/PASSWORD/TOP",
    "/PRESENTATION/ADVANCED/COMMON/TOP",
    "/PRESENTATION/ADVANCED/FORCE_PASSWORD/TOP",
    "/PRESENTATION/HTML/TOP/INDEX.HTML",
    "/PRESENTATION/HTML/TOP/PRTINFO.HTML",
)


# Seiten, die beim Durchsuchen nie aufgerufen werden (keine Aktionen ausloesen)
EP_WC_BLOCK = ("logout", "logoff", "reset", "reboot", "delete", "restore", "firmware",
               "update", "initial")
_EP_REDIR_RE = re.compile(r"""(?:url\s*=\s*|location(?:\.href)?\s*=\s*|location\.(?:replace|assign)\s*\(\s*|window\.open\s*\(\s*)['"]?([^'"\s>;)]+)""", re.I)


def _ep_redirects(html, page_url, base, seen):
    """v1.9.3: Ziele von Meta-Refresh/JavaScript-Weiterleitungen (nur eigener Host,
    keine Aktions-Seiten wie Logout/Reset)."""
    out = []
    for m in _EP_REDIR_RE.finditer(html or ""):
        full = _urljoin(page_url, m.group(1))
        if (_ep_same_host(full, base) and full not in seen and full not in out
                and not any(k in full.lower() for k in EP_WC_BLOCK)):
            out.append(full)
    return out


def ep_wc_login(base, password, user="", timeout=6, max_pages=24):
    """-> dict(ok, msg, session, login_page, action, fields). Wirft nicht."""
    out = {"ok": False, "msg": "", "session": None, "login_page": "", "action": "",
           "fields": {}, "method": "post"}
    if not EP_HAVE_HTTP:
        out["msg"] = "Modul 'requests' fehlt"
        return out
    if not password:
        out["msg"] = "kein Admin-Passwort gespeichert (Einstellungen)"
        return out
    s = _ep_requests.Session()
    out["session"] = s
    root = base.rstrip("/")
    # v1.8.2: Epson-Startseite leitet per JavaScript/Meta-Refresh weiter (keine Links)
    # -> bekannte Web-Config-Seiten direkt mit pruefen
    todo = [root + "/"] + [root + p for p in EP_WC_LOGIN_PATHS]
    seen = set()
    key_words = ("login", "logon", "admin", "password", "passwd", "auth", "anmeld",
                 "advanced", "presentation")
    found = None
    trail = []
    while todo and len(seen) < max_pages:
        url = todo.pop(0)
        if url in seen:
            continue
        seen.add(url)
        try:
            r = s.get(url, timeout=timeout, verify=False, allow_redirects=True)
        except Exception as e:
            out["msg"] = "Web Config nicht erreichbar: %s" % e
            trail.append("%s -> %s" % (url.split("://", 1)[-1], type(e).__name__))
            if isinstance(e, _ep_requests.exceptions.ConnectionError):
                break                       # v1.9.3: Host nicht erreichbar -> nicht alle Seiten abwarten
            continue
        trail.append("%s -> %s" % (url.split("://", 1)[-1], r.status_code))
        if r.status_code >= 400 or not _ep_same_host(r.url, base):
            continue                        # v1.9.3: Umleitung auf fremden Host ignorieren
        has_pw, sc = _ep_has_pw_form(r.text)
        if has_pw:
            for f in sc.forms:
                npw = sum(1 for i in f["inputs"] if i["type"] == "password")
                # genau EIN Passwortfeld = Anmeldung (mehrere = Passwort aendern)
                if npw == 1:
                    found = (r.url, f)
                    break
            if found:
                break
        # Weiterleitungen per Meta-Refresh / JavaScript (location=..., location.replace(...))
        todo = _ep_redirects(r.text, r.url, base, seen) + todo
        # Frames immer folgen, Links nur mit Login-Bezug (keine Aktionen ausloesen)
        nxt = []
        for tag, href, title in sc.links:
            full = _urljoin(r.url, href)
            if not _ep_same_host(full, base):
                continue
            low = (href + " " + title).lower()
            if tag in ("frame", "iframe") or any(k in low for k in key_words):
                if not any(k in low for k in EP_WC_BLOCK):
                    nxt.append(full)
        todo = nxt + todo
    out["trail"] = trail
    if not found:
        out["msg"] = ("Kein Anmeldeformular gefunden (%d Seiten geprueft: %s)" % (
            len(seen), "; ".join(trail[:8]))) if trail else (out["msg"] or "keine Seite erreichbar")
        return out
    page, form = found
    if not _ep_same_host(_urljoin(page, form["action"] or page), base):
        out["msg"] = "Anmeldeformular zeigt auf einen fremden Server - abgebrochen (Passwort nicht gesendet)"
        return out
    fields = {}
    for i in form["inputs"]:
        if not i["name"]:
            continue
        if i["type"] == "password":
            fields[i["name"]] = password
        elif i["type"] in ("hidden",):
            fields[i["name"]] = i["value"]
        elif i["type"] in ("text", "email") and any(k in i["name"].lower() for k in
                                                    ("user", "name", "login", "account", "id")):
            fields[i["name"]] = user or i["value"] or "admin"
        elif i["type"] in ("submit", "button") and i["name"] and i["name"] not in fields:
            fields[i["name"]] = i["value"]
    action = _urljoin(page, form["action"] or page)
    out.update(login_page=page, action=action, fields=fields, method=form["method"])
    try:
        if form["method"] == "get":
            r = s.get(action, params=fields, timeout=timeout, verify=False, allow_redirects=True)
        else:
            r = s.post(action, data=fields, timeout=timeout, verify=False, allow_redirects=True,
                       headers={"Referer": page})
    except Exception as e:
        out["msg"] = "Anmeldung fehlgeschlagen: %s" % e
        return out
    still_pw, _sc = _ep_has_pw_form(r.text)
    low = r.text.lower()
    bad = any(k in low for k in ("incorrect", "invalid password", "falsch", "ungueltig",
                                 "ungültig", "wrong password", "failed"))
    good = any(k in low for k in ("logout", "log out", "abmelden", "logoff")) or not still_pw
    if r.status_code < 400 and good and not bad:
        out["ok"] = True
        out["msg"] = "Admin angemeldet (%s)" % action.split("://", 1)[-1]
    else:
        out["msg"] = "Anmeldung abgelehnt (HTTP %s%s) - Admin-Passwort pruefen" % (
            r.status_code, ", Passwortformular erscheint erneut" if still_pw else "")
    return out


class _EpFormFull(_HTMLParser):
    """Liest Formulare inkl. Checkbox-/Radio-/Select-Zustand und einem Text-Label
    (letzter sichtbarer Text vor dem Feld bzw. <label for=...>)."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.forms = []
        self.links = []
        self._cur = None
        self._sel = None
        self._last_text = ""
        self._labels = {}
        self._lab_for = None
        self._in_opt = None
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v if v is not None else "") for k, v in attrs}
        t = tag.lower()
        if t in ("script", "style"):
            self._skip += 1
        elif t == "form":
            self._cur = {"action": a.get("action", ""), "method": (a.get("method") or "get").lower(),
                         "fields": []}
            self.forms.append(self._cur)
        elif t == "label":
            self._lab_for = a.get("for") or None
        elif t == "input" and self._cur is not None:
            self._cur["fields"].append({
                "kind": (a.get("type") or "text").lower(), "name": a.get("name", ""),
                "id": a.get("id", ""), "value": a.get("value", ""),
                "checked": "checked" in a, "disabled": "disabled" in a,
                "label": self._last_text})
        elif t == "select" and self._cur is not None:
            self._sel = {"kind": "select", "name": a.get("name", ""), "id": a.get("id", ""),
                         "options": [], "value": None, "disabled": "disabled" in a,
                         "label": self._last_text}
            self._cur["fields"].append(self._sel)
        elif t == "option" and self._sel is not None:
            # v1.8.0: </option> ist optional -> vorherige Option hier abschliessen
            if self._in_opt is not None and self._in_opt["value"] is None:
                self._in_opt["value"] = self._in_opt["text"].strip()
            self._in_opt = {"value": a.get("value"), "text": "", "selected": "selected" in a}
            self._sel["options"].append(self._in_opt)
        elif t in ("a", "frame", "iframe"):
            href = a.get("href") or a.get("src") or ""
            if href and not href.lower().startswith(("javascript:", "mailto:", "#")):
                self.links.append((t, href, a.get("title", "")))
                self._link_href = href

    def handle_endtag(self, tag):
        t = tag.lower()
        if t in ("script", "style"):
            self._skip = max(0, self._skip - 1)
        elif t == "form":
            self._cur = None
        elif t == "select":
            if self._in_opt is not None and self._in_opt["value"] is None:
                self._in_opt["value"] = self._in_opt["text"].strip()
            self._in_opt = None
            if self._sel is not None:
                sel = [o for o in self._sel["options"] if o["selected"]] or self._sel["options"][:1]
                if sel:
                    self._sel["value"] = sel[0]["value"] if sel[0]["value"] is not None else sel[0]["text"]
            self._sel = None
        elif t == "option":
            if self._in_opt is not None and self._in_opt["value"] is None:
                self._in_opt["value"] = self._in_opt["text"]
            self._in_opt = None
        elif t == "label":
            self._lab_for = None
        elif t == "a":
            self._link_href = None          # v1.9.3: Linktext endet mit </a>

    def handle_data(self, data):
        if self._skip:
            return
        txt = " ".join(data.split())
        if not txt:
            return
        if self._in_opt is not None:
            self._in_opt["text"] += txt
            return
        if self._lab_for:
            self._labels[self._lab_for] = (self._labels.get(self._lab_for, "") + " " + txt).strip()
        if self._cur is not None and self._cur["fields"] and \
                "after" not in self._cur["fields"][-1]:
            self._cur["fields"][-1]["after"] = txt[:40]     # v1.18.1: Text hinter dem Feld
        if self.links and getattr(self, "_link_href", None):
            # Linktext merken (fuer die Suche nach "Protocol")
            t, href, title = self.links[-1]
            if href == self._link_href and len(title) < 120:
                self.links[-1] = (t, href, (title + " " + txt).strip())
        self._last_text = txt[:80]

    def finish(self):
        for f in self.forms:
            for fld in f["fields"]:
                if fld.get("id") and fld["id"] in self._labels:
                    fld["label"] = self._labels[fld["id"]]
        self._link_href = None


def _ep_parse_full(html):
    p = _EpFormFull()
    try:
        p.feed(html or "")
    except Exception:
        pass
    p.finish()
    return p


def ep_wc_find_page(session, base, words=("protocol", "protokoll"), timeout=6, max_pages=40,
                    start=None):
    """Sucht (als Admin-Session) eine Web-Config-Seite, deren Link/URL eines der Worte
    enthaelt und die ein Formular hat. -> (url, html) oder (None, msg)"""
    root = base.rstrip("/")
    # v1.9.3: wie beim Login - Startseite leitet nur per JavaScript weiter
    todo = ([start] if start else []) + [root + "/"] + [root + p for p in EP_WC_LOGIN_PATHS]
    seen = set()
    cands = []
    text_hits = set()
    while todo and len(seen) < max_pages:
        url = todo.pop(0)
        if url in seen:
            continue
        seen.add(url)
        try:
            r = session.get(url, timeout=timeout, verify=False, allow_redirects=True)
        except Exception:
            continue
        if not _ep_same_host(r.url, base):
            continue
        hit = any(w in url.lower() for w in words) or url in text_hits
        p = _ep_parse_full(r.text)
        if hit and p.forms and any(f["fields"] for f in p.forms):
            return r.url, r.text
        for tag, href, title in p.links:
            full = _urljoin(r.url, href)
            if not _ep_same_host(full, base):
                continue
            low = (href + " " + title).lower()
            if any(k in low for k in EP_WC_BLOCK):
                continue
            if any(w in low for w in words):
                text_hits.add(full)
                cands.insert(0, full)
            elif tag in ("frame", "iframe") or any(k in low for k in ("network", "netzwerk",
                                                                       "security", "sicherheit",
                                                                       "menu", "advanced", "top")):
                cands.append(full)
        todo = [c for c in cands if c not in seen] + _ep_redirects(r.text, r.url, base, seen) + todo
        cands = []
    return None, "Protokoll-Seite nicht gefunden (%d Seiten geprueft)" % len(seen)


def ep_wc_submit(session, page_url, form, values, timeout=8):
    """Sendet ein Formular mit geaenderten Werten. values: name -> wert bzw. fuer
    Checkboxen name -> bool. Alle anderen Felder bleiben wie geladen."""
    data = []
    for f in form["fields"]:
        nm = f.get("name")
        if not nm or f.get("disabled"):
            continue
        k = f["kind"]
        if k == "checkbox":
            on = values.get(("cb", nm, f.get("value")), f.get("checked"))
            if on:
                data.append((nm, f.get("value") or "on"))
        elif k == "radio":
            want = values.get(("radio", nm))
            if want is not None:
                if f.get("value") == want:
                    data.append((nm, want))
            elif f.get("checked"):
                data.append((nm, f.get("value")))
        elif k == "select":
            data.append((nm, values.get(("sel", nm), f.get("value") or "")))
        elif k in ("submit", "button", "image", "reset"):
            continue
        else:
            data.append((nm, values.get(("txt", nm), f.get("value", ""))))
    # erster Submit-Button mitsenden (manche Firmware erwartet ihn)
    for f in form["fields"]:
        if f["kind"] == "submit" and f.get("name"):
            data.append((f["name"], f.get("value", "")))
            break
    action = _urljoin(page_url, form["action"] or page_url)
    if form["method"] == "get":
        r = session.get(action, params=data, timeout=timeout, verify=False, allow_redirects=True)
    else:
        r = session.post(action, data=data, timeout=timeout, verify=False, allow_redirects=True,
                         headers={"Referer": page_url})
    return r


def ep_is_enable_option(text):
    # v1.8.0: kurze Woerter (ein/on/use) nur als ganzes Wort ("none"/"keine" sind KEIN an)
    t = (text or "").lower()
    words = set(re.findall(r"[a-z\u00e4\u00f6\u00fc]+", t))
    pos = any(k in t for k in ("enable", "aktiv", "erlaub", "allow", "verwenden")) or \
        bool(words & {"ein", "on", "use", "an"})
    neg = any(k in t for k in ("disable", "deaktiv", "nicht", "don't", "do not", "kein", "none")) or \
        bool(words & {"aus", "off", "no", "nein"})
    return pos and not neg


def ep_autologin_html(action, fields, method="post"):
    """Kleine HTML-Seite, die das Login-Formular im Browser selbst absendet
    (Browser bekommt dadurch eigene Admin-Session)."""
    import html as _html
    inputs = "".join('<input type="hidden" name="%s" value="%s">' % (
        _html.escape(k, True), _html.escape(v, True)) for k, v in fields.items())
    return ("<!doctype html><html><head><meta charset='utf-8'><title>Web Config Admin</title></head>"
            "<body style='font-family:sans-serif;background:#0b1016;color:#e9f1f8'>"
            "<p>Melde bei der Epson Web Config als Administrator an ...</p>"
            "<form id='f' method='%s' action='%s'>%s</form>"
            "<script>document.getElementById('f').submit();</script></body></html>"
            % (method, _html.escape(action, True), inputs))


# ============================================================================
#  v1.18.1  SCANNER  (eSCL / AirScan)  +  SCAN-EINSTELLUNGEN DER WEB CONFIG
# ----------------------------------------------------------------------------
#  eSCL ist die Scan-Schnittstelle des Druckers im Netzwerk (wie AirScan/Mopria):
#    GET  /eSCL/ScannerCapabilities  -> alles, was der Scanner kann
#    GET  /eSCL/ScannerStatus        -> Zustand Scanner / Einzug
#    POST /eSCL/ScanJobs             -> Scanauftrag mit allen Einstellungen
#    GET  <Job>/NextDocument         -> Seite(n) abholen (bis HTTP 404)
#  Die Geraete-Einstellungen fuer Scannen (Netzwerkscan, WSD, Document Capture
#  Pro, Kontakte, Voreinstellungen Scan in Ordner/E-Mail ...) liegen in der Web
#  Config und werden mit der Admin-Anmeldung als Formular gelesen/geschrieben.
# ============================================================================
ESCL_NS_SCAN = "http://schemas.hp.com/imaging/escl/2011/05/03"
ESCL_NS_PWG = "http://www.pwg.org/schemas/2010/12/sm"
ESCL_PER_MM = 300.0 / 25.4            # eSCL-Einheit: 1/300 Zoll

ESCL_SRC_TXT = {"Platen": "Vorlagenglas", "Feeder": "Einzug (ADF) einseitig",
                "FeederDuplex": "Einzug (ADF) beidseitig", "Camera": "Kamera"}
ESCL_COLOR_TXT = {"RGB24": "Farbe (24 Bit)", "RGB48": "Farbe (48 Bit)",
                  "Grayscale8": "Graustufen (8 Bit)", "Grayscale16": "Graustufen (16 Bit)",
                  "BlackAndWhite1": "Schwarzweiss (1 Bit)"}
ESCL_FMT_TXT = {"application/pdf": "PDF", "image/jpeg": "JPEG", "image/png": "PNG",
                "image/tiff": "TIFF", "image/heic": "HEIC", "image/bmp": "BMP",
                "image/pwg-raster": "PWG-Raster", "image/urf": "URF",
                "application/octet-stream": "Rohdaten",
                "application/vnd.ms-xpsdocument": "XPS", "application/oxps": "OpenXPS"}
ESCL_FMT_EXT = {"application/pdf": ".pdf", "image/jpeg": ".jpg", "image/png": ".png",
                "image/tiff": ".tif", "image/heic": ".heic", "image/bmp": ".bmp",
                "image/pwg-raster": ".pwg", "image/urf": ".urf",
                "application/vnd.ms-xpsdocument": ".xps", "application/oxps": ".oxps"}
ESCL_INTENT_TXT = {"Document": "Dokument", "TextAndGraphic": "Text und Grafik",
                   "Photo": "Foto", "Preview": "Vorschau", "Object": "Objekt (3D)",
                   "BusinessCard": "Visitenkarte"}
ESCL_ADJ = [  # eSCL-Name, Anzeige
    ("Brightness", "Helligkeit"), ("Contrast", "Kontrast"), ("Sharpen", "Schaerfe"),
    ("Threshold", "Schwellwert (Schwarzweiss)"), ("Highlight", "Lichter"),
    ("Shadow", "Schatten"), ("NoiseRemoval", "Rauschunterdrueckung"), ("Gamma", "Gamma"),
    ("CompressionFactor", "Kompression (JPEG)"),
]
ESCL_PAPER = [  # Anzeige, Breite mm, Hoehe mm  (None = ganze Flaeche, "custom" = eigene Masse)
    ("Ganze Flaeche (maximal)", None, None),
    ("A4  210 x 297 mm", 210.0, 297.0),
    ("A5  148 x 210 mm", 148.0, 210.0),
    ("A5 quer  210 x 148 mm", 210.0, 148.0),
    ("A6  105 x 148 mm", 105.0, 148.0),
    ("B5  182 x 257 mm", 182.0, 257.0),
    ("Letter  216 x 279 mm", 215.9, 279.4),
    ("Legal  216 x 356 mm", 215.9, 355.6),
    ("Foto 10 x 15 cm", 100.0, 150.0),
    ("Foto 13 x 18 cm", 127.0, 178.0),
    ("Visitenkarte  85 x 55 mm", 85.0, 55.0),
    ("Benutzerdefiniert (mm)", "custom", "custom"),
]
ESCL_RES_STEPS = (75, 100, 150, 200, 240, 300, 400, 600, 1200, 2400, 4800)

# Ersatzwerte (typisch WF-7830), solange die Faehigkeiten nicht geladen sind
_ESCL_FALLBACK_SRC = {
    "min_w": 16, "max_w": 2550, "min_h": 16, "max_h": 3508, "max_regions": 1,
    "colors": ["RGB24", "Grayscale8", "BlackAndWhite1"],
    "formats": ["application/pdf", "image/jpeg"], "formats_ext": [],
    "res": [(75, 75), (100, 100), (150, 150), (200, 200), (300, 300), (600, 600), (1200, 1200)],
    "intents": ["Document", "TextAndGraphic", "Photo", "Preview"],
    "color_spaces": [], "binary": [], "optical": "",
}
ESCL_FALLBACK = {"version": "2.0", "model": "", "serial": "", "uuid": "", "admin": "",
                 "sources": {"Platen": dict(_ESCL_FALLBACK_SRC),
                             "Feeder": dict(_ESCL_FALLBACK_SRC, max_h=4200),
                             "FeederDuplex": dict(_ESCL_FALLBACK_SRC, max_h=4200)},
                 "adjust": {}, "blank": False, "blank_remove": False, "adf": {},
                 "fallback": True}

ESCL_DEFAULT_OPTS = {
    "source": "Platen", "intent": "Document", "color": "RGB24", "res": "300",
    "format": "application/pdf", "paper": "A4  210 x 297 mm", "custom_w": "210",
    "custom_h": "297", "off_x": "0", "off_y": "0", "adjust": {}, "binary": "",
    "color_space": "", "blank": False, "blank_remove": False, "merge_pdf": True,
    "open_after": True, "folder": "", "prefix": "Scan",
}


def _escl_local(tag):
    return str(tag).rsplit("}", 1)[-1]


def _escl_kids(el, name):
    return [c for c in list(el) if _escl_local(c.tag) == name]


def _escl_find(el, *path):
    cur = [el]
    for name in path:
        nxt = []
        for c in cur:
            nxt.extend(_escl_kids(c, name))
        cur = nxt
    return cur


def _escl_text(el, *path):
    r = _escl_find(el, *path)
    return (r[0].text or "").strip() if r else ""


def _escl_int(s, default=None):
    try:
        return int(float(str(s).strip()))
    except Exception:
        return default


def _escl_input_caps(ic):
    d = {"min_w": _escl_int(_escl_text(ic, "MinWidth"), 16),
         "max_w": _escl_int(_escl_text(ic, "MaxWidth"), 2550),
         "min_h": _escl_int(_escl_text(ic, "MinHeight"), 16),
         "max_h": _escl_int(_escl_text(ic, "MaxHeight"), 3508),
         "max_regions": _escl_int(_escl_text(ic, "MaxScanRegions"), 1),
         "colors": [], "formats": [], "formats_ext": [], "res": [], "intents": [],
         "color_spaces": [], "binary": [],
         "optical": ""}
    ox, oy = _escl_text(ic, "MaxOpticalXResolution"), _escl_text(ic, "MaxOpticalYResolution")
    if ox:
        d["optical"] = "%s x %s dpi" % (ox, oy or ox)

    def add(lst, v):
        v = (v or "").strip()
        if v and v not in lst:
            lst.append(v)
    for prof in _escl_find(ic, "SettingProfiles", "SettingProfile"):
        for cm in _escl_find(prof, "ColorModes", "ColorMode"):
            add(d["colors"], cm.text)
        for df in _escl_find(prof, "DocumentFormats"):
            for c in list(df):
                if _escl_local(c.tag) == "DocumentFormat":
                    add(d["formats"], c.text)
                elif _escl_local(c.tag) == "DocumentFormatExt":
                    add(d["formats_ext"], c.text)
                    add(d["formats"], c.text)
        for dr in _escl_find(prof, "SupportedResolutions", "DiscreteResolutions",
                             "DiscreteResolution"):
            x = _escl_int(_escl_text(dr, "XResolution"))
            y = _escl_int(_escl_text(dr, "YResolution"), x)
            if x and (x, y) not in d["res"]:
                d["res"].append((x, y))
        for rr in _escl_find(prof, "SupportedResolutions", "ResolutionRange"):
            lo = _escl_int(_escl_text(rr, "XResolutionRange", "Min"), 75)
            hi = _escl_int(_escl_text(rr, "XResolutionRange", "Max"), 600)
            for st in ESCL_RES_STEPS:
                if lo <= st <= hi and (st, st) not in d["res"]:
                    d["res"].append((st, st))
        for cs in _escl_find(prof, "ColorSpaces", "ColorSpace"):
            add(d["color_spaces"], cs.text)
        for br in _escl_find(prof, "BinaryRenderings", "BinaryRendering"):
            add(d["binary"], br.text)
    for it in _escl_find(ic, "SupportedIntents", "Intent") + \
            _escl_find(ic, "SupportedIntents", "SupportedIntent"):
        add(d["intents"], it.text)
    d["res"].sort()
    if not d["colors"]:
        d["colors"] = list(_ESCL_FALLBACK_SRC["colors"])
    if not d["formats"]:
        d["formats"] = list(_ESCL_FALLBACK_SRC["formats"])
    if not d["res"]:
        d["res"] = list(_ESCL_FALLBACK_SRC["res"])
    return d


def escl_parse_caps(xml_bytes):
    """ScannerCapabilities (XML) -> dict. Wirft bei kaputtem XML."""
    import xml.etree.ElementTree as _ET
    root = _ET.fromstring(xml_bytes)
    caps = {"version": _escl_text(root, "Version"), "model": _escl_text(root, "MakeAndModel"),
            "serial": _escl_text(root, "SerialNumber"), "uuid": _escl_text(root, "UUID"),
            "admin": _escl_text(root, "AdminURI"), "sources": {}, "adjust": {},
            "blank": False, "blank_remove": False, "adf": {}, "fallback": False}
    plat = _escl_find(root, "Platen", "PlatenInputCaps")
    if plat:
        caps["sources"]["Platen"] = _escl_input_caps(plat[0])
    adf = _escl_find(root, "Adf")
    if adf:
        a = adf[0]
        simplex = _escl_find(a, "AdfSimplexInputCaps")
        duplex = _escl_find(a, "AdfDuplexInputCaps")
        opts = [(x.text or "").strip() for x in _escl_find(a, "AdfOptions", "AdfOption")]
        if simplex:
            caps["sources"]["Feeder"] = _escl_input_caps(simplex[0])
        if duplex:
            caps["sources"]["FeederDuplex"] = _escl_input_caps(duplex[0])
        elif "Duplex" in opts and simplex:
            caps["sources"]["FeederDuplex"] = _escl_input_caps(simplex[0])
        caps["adf"] = {"capacity": _escl_text(a, "FeederCapacity"), "options": opts}
    cam = _escl_find(root, "Camera", "CameraInputCaps")
    if cam:
        caps["sources"]["Camera"] = _escl_input_caps(cam[0])
    for name, _lbl in ESCL_ADJ:
        sup = _escl_find(root, name + "Support")
        if sup:
            s = sup[0]
            lo = _escl_int(_escl_text(s, "Min"), 0)
            hi = _escl_int(_escl_text(s, "Max"), 100)
            caps["adjust"][name] = {"min": lo, "max": hi,
                                    "normal": _escl_int(_escl_text(s, "Normal"), (lo + hi) // 2),
                                    "step": max(1, _escl_int(_escl_text(s, "Step"), 1) or 1)}
    caps["blank"] = _escl_text(root, "BlankPageDetection").lower() == "true"
    caps["blank_remove"] = _escl_text(root, "BlankPageDetectionAndRemoval").lower() == "true"
    return caps


def escl_norm_caps(caps):
    """Aus der Config geladene Faehigkeiten (JSON: Listen statt Tupel) pruefen."""
    try:
        if not caps or not caps.get("sources"):
            return None
        for sc in caps["sources"].values():
            sc["res"] = [tuple(int(v) for v in r[:2]) for r in sc.get("res") or []] or \
                list(_ESCL_FALLBACK_SRC["res"])
            for k, dv in _ESCL_FALLBACK_SRC.items():
                sc.setdefault(k, dv)
        caps.setdefault("adjust", {})
        return caps
    except Exception:
        return None


def escl_parse_status(xml_bytes):
    import xml.etree.ElementTree as _ET
    root = _ET.fromstring(xml_bytes)
    jobs = []
    for ji in _escl_find(root, "Jobs", "JobInfo"):
        jobs.append({"uri": _escl_text(ji, "JobUri"), "state": _escl_text(ji, "JobState"),
                     "done": _escl_text(ji, "ImagesCompleted")})
    return {"state": _escl_text(root, "State"), "adf": _escl_text(root, "AdfState"), "jobs": jobs}


ESCL_STATE_TXT = {"Idle": "Bereit", "Processing": "Scannt", "Testing": "Selbsttest",
                  "Stopped": "Gestoppt", "Down": "Ausser Betrieb",
                  "ScannerAdfLoaded": "Vorlage eingelegt", "ScannerAdfEmpty": "leer",
                  "ScannerAdfJam": "Papierstau", "ScannerAdfDoorOpen": "Abdeckung offen",
                  "ScannerAdfProcessing": "zieht ein", "ScannerAdfMispick": "Fehleinzug",
                  "ScannerAdfHatchOpen": "Klappe offen", "ScannerAdfDuplexPageTooShort":
                  "Seite zu kurz fuer beidseitig", "ScannerAdfDuplexPageTooLong":
                  "Seite zu lang fuer beidseitig", "ScannerAdfMultipickDetected":
                  "Doppeleinzug", "ScannerAdfInputTrayFailed": "Einzug defekt",
                  "ScannerAdfInputTrayOverloaded": "Einzug ueberfuellt"}


def escl_res_text(r):
    x, y = r
    return ("%d dpi" % x) if x == y else ("%d x %d dpi" % (x, y))


def escl_paper_units(opts, src_caps):
    """-> (x, y, w, h) in 1/300 Zoll, an die Scanflaeche angepasst."""
    mw, mh = src_caps.get("max_w") or 2550, src_caps.get("max_h") or 3508
    name = opts.get("paper") or ""
    sel = next((p for p in ESCL_PAPER if p[0] == name), ESCL_PAPER[1])

    def mm(v, d):
        try:
            return max(0.0, float(str(v).replace(",", ".")))
        except Exception:
            return d
    if sel[1] is None:
        w, h = mw, mh
    elif sel[1] == "custom":
        w = int(round(mm(opts.get("custom_w"), 210.0) * ESCL_PER_MM))
        h = int(round(mm(opts.get("custom_h"), 297.0) * ESCL_PER_MM))
    else:
        w, h = int(round(sel[1] * ESCL_PER_MM)), int(round(sel[2] * ESCL_PER_MM))
    x = int(round(mm(opts.get("off_x"), 0.0) * ESCL_PER_MM))
    y = int(round(mm(opts.get("off_y"), 0.0) * ESCL_PER_MM))
    x, y = min(x, max(0, mw - 16)), min(y, max(0, mh - 16))
    w = max(src_caps.get("min_w") or 16, min(w, mw - x))
    h = max(src_caps.get("min_h") or 16, min(h, mh - y))
    return x, y, w, h


def escl_settings_xml(opts, caps):
    """Scan-Einstellungen (dict) -> eSCL ScanSettings-XML. Nur was das Geraet kann."""
    src = opts.get("source") or "Platen"
    if src not in caps["sources"]:
        src = next(iter(caps["sources"]), "Platen")
    sc = caps["sources"].get(src) or _ESCL_FALLBACK_SRC
    x, y, w, h = escl_paper_units(opts, sc)
    try:
        parts = str(opts.get("res") or "300").lower().replace("dpi", "").replace(" ", "").split("x")
        rx = int(parts[0])
        ry = int(parts[1]) if len(parts) > 1 and parts[1] else rx
    except Exception:
        rx = ry = 300
    if sc.get("res") and (rx, ry) not in sc["res"]:
        rx, ry = min(sc["res"], key=lambda r: abs(r[0] - rx) + abs(r[1] - ry))
    color = opts.get("color") if opts.get("color") in sc["colors"] else sc["colors"][0]
    fmt = opts.get("format") if opts.get("format") in sc["formats"] else sc["formats"][0]
    ver = caps.get("version") or "2.0"
    o = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<scan:ScanSettings xmlns:scan="%s" xmlns:pwg="%s">' % (ESCL_NS_SCAN, ESCL_NS_PWG),
         '<pwg:Version>%s</pwg:Version>' % ver]
    intent = opts.get("intent") or ""
    if intent and (not sc.get("intents") or intent in sc["intents"]):
        o.append('<scan:Intent>%s</scan:Intent>' % intent)
    o += ['<pwg:ScanRegions pwg:MustHonor="false"><pwg:ScanRegion>',
          '<pwg:ContentRegionUnits>escl:ThreeHundredthsOfInches</pwg:ContentRegionUnits>',
          '<pwg:XOffset>%d</pwg:XOffset><pwg:YOffset>%d</pwg:YOffset>' % (x, y),
          '<pwg:Width>%d</pwg:Width><pwg:Height>%d</pwg:Height>' % (w, h),
          '</pwg:ScanRegion></pwg:ScanRegions>']
    o.append('<pwg:DocumentFormat>%s</pwg:DocumentFormat>' % fmt)
    if sc.get("formats_ext"):
        o.append('<scan:DocumentFormatExt>%s</scan:DocumentFormatExt>' % fmt)
    o.append('<pwg:InputSource>%s</pwg:InputSource>' % (
        "Platen" if src == "Platen" else "Camera" if src == "Camera" else "Feeder"))
    o.append('<scan:XResolution>%d</scan:XResolution><scan:YResolution>%d</scan:YResolution>'
             % (rx, ry))
    o.append('<scan:ColorMode>%s</scan:ColorMode>' % color)
    if opts.get("color_space") and opts["color_space"] in sc.get("color_spaces", []):
        o.append('<scan:ColorSpace>%s</scan:ColorSpace>' % opts["color_space"])
    if color == "BlackAndWhite1" and opts.get("binary") in sc.get("binary", []):
        o.append('<scan:BinaryRendering>%s</scan:BinaryRendering>' % opts["binary"])
    if src in ("Feeder", "FeederDuplex"):
        o.append('<scan:Duplex>%s</scan:Duplex>' % ("true" if src == "FeederDuplex" else "false"))
    adj = opts.get("adjust") or {}
    for name, _lbl in ESCL_ADJ:
        a = caps.get("adjust", {}).get(name)
        if not a or (name == "Threshold" and color != "BlackAndWhite1"):
            continue
        v = _escl_int(adj.get(name), a["normal"])
        v = max(a["min"], min(a["max"], v))
        o.append('<scan:%s>%d</scan:%s>' % (name, v, name))
    if caps.get("blank") and opts.get("blank"):
        o.append('<scan:BlankPageDetection>true</scan:BlankPageDetection>')
    if caps.get("blank_remove") and opts.get("blank_remove"):
        o.append('<scan:BlankPageDetectionAndRemoval>true</scan:BlankPageDetectionAndRemoval>')
    o.append('</scan:ScanSettings>')
    return "\n".join(o), src, fmt


class EsclClient:
    """eSCL ueber http (Port 80) bzw. https (Port 443, selbstsigniert)."""

    def __init__(self, ip, timeout=6, base=None):
        self.ip = ip
        self.timeout = timeout
        self.base = base
        self.s = _ep_requests.Session() if EP_HAVE_HTTP else None

    def _req(self, method, path, **kw):
        if self.s is None:
            raise RuntimeError("Modul 'requests' fehlt")
        bases = [self.base] if self.base else ["http://%s/eSCL" % self.ip,
                                               "https://%s/eSCL" % self.ip]
        last = None
        for b in bases:
            try:
                r = self.s.request(method, b + path, timeout=kw.pop("timeout", self.timeout),
                                   verify=False, allow_redirects=True, **kw)
            except Exception as e:
                last = e
                continue
            if r.status_code < 400:
                self.base = b
                return r
            last = r
            if self.base:
                return r
        if isinstance(last, Exception):
            raise last
        return last

    def caps(self):
        r = self._req("GET", "/ScannerCapabilities")
        if r.status_code != 200:
            raise RuntimeError("ScannerCapabilities: HTTP %s - eSCL (AirScan) im Drucker "
                               "aktiv? (Web Config: Netzwerkscan/AirPrint)" % r.status_code)
        return escl_parse_caps(r.content)

    def status(self):
        r = self._req("GET", "/ScannerStatus")
        if r.status_code != 200:
            raise RuntimeError("ScannerStatus: HTTP %s" % r.status_code)
        return escl_parse_status(r.content)

    def scan(self, xml, out_dir, stem, ext, single=False, progress=None, stop=None):
        """Scanauftrag senden, alle Seiten abholen -> Liste der Dateien."""
        r = None
        for _i in range(6):
            r = self._req("POST", "/ScanJobs", data=xml.encode("utf-8"),
                          headers={"Content-Type": "text/xml"})
            if r.status_code != 503:
                break
            if progress:
                progress("Scanner beschaeftigt - warte ...")
            time.sleep(2)
        if r.status_code not in (200, 201):
            raise RuntimeError("Scanauftrag abgelehnt: HTTP %s %s" % (
                r.status_code, " ".join((r.text or "")[:160].split())))
        loc = r.headers.get("Location") or ""
        if not loc:
            raise RuntimeError("Drucker hat keinen Auftrag zurueckgegeben (Location fehlt)")
        job = _urljoin(self.base + "/", loc).rstrip("/")
        os.makedirs(out_dir, exist_ok=True)
        files = []
        t_end = time.time() + 240
        while True:
            if stop and stop():
                try:
                    self.s.delete(job, timeout=self.timeout, verify=False)
                except Exception:
                    pass
                break
            try:
                rr = self.s.get(job + "/NextDocument", timeout=max(90, self.timeout * 10),
                                verify=False)
            except Exception as e:
                if files:
                    break
                raise RuntimeError("Seite abholen: %s" % e)
            if rr.status_code == 200 and rr.content:
                n = len(files) + 1
                path = os.path.join(out_dir, "%s%s%s" % (stem, "" if n == 1 else "_%03d" % n, ext))
                with open(path, "wb") as fh:
                    fh.write(rr.content)
                files.append(path)
                if progress:
                    progress("Seite %d empfangen (%d kB)" % (n, len(rr.content) // 1024))
                if single:
                    break
                continue
            if rr.status_code == 503 and time.time() < t_end:
                time.sleep(1)
                continue
            if rr.status_code in (404, 410) or files:
                break
            raise RuntimeError("Seite abholen: HTTP %s" % rr.status_code)
        return files


def escl_merge_pdf(files, target):
    """Mehrere PDF-Seiten zu einer Datei. -> True/False (pypdf noetig)."""
    try:
        from pypdf import PdfWriter, PdfReader
    except Exception:
        return False
    try:
        w = PdfWriter()
        for f in files:
            for pg in PdfReader(f).pages:
                w.add_page(pg)
        with open(target, "wb") as fh:
            w.write(fh)
        for f in files:
            if os.path.abspath(f) != os.path.abspath(target):
                os.remove(f)
        return True
    except Exception:
        return False


def escl_scan_dir():
    return os.path.join(_documents_dir(), "Studio Control App", "Scans")


# Web Config: alle Seiten mit Scan-Bezug finden (als Admin)
EP_WC_SCAN_WORDS = ("scan", "wsd", "capture", "dcp", "contact", "kontakt", "adress",
                    "address", "folder", "ordner", "email", "e-mail", "mail", "airprint",
                    "escl", "copy", "kopie")


def ep_wc_find_pages(session, base, words=EP_WC_SCAN_WORDS, timeout=6, max_pages=80,
                     start=None):
    """Durchsucht die Web Config und liefert alle Seiten mit Formular, deren URL oder
    Linktext eines der Worte enthaelt -> Liste [(url, titel)]."""
    root = base.rstrip("/")
    todo = ([start] if start else []) + [root + "/"] + [root + p for p in EP_WC_LOGIN_PATHS]
    seen, found, titles = set(), [], {}
    while todo and len(seen) < max_pages:
        url = todo.pop(0)
        if url in seen:
            continue
        seen.add(url)
        try:
            r = session.get(url, timeout=timeout, verify=False, allow_redirects=True)
        except Exception:
            continue
        if r.status_code >= 400 or not _ep_same_host(r.url, base):
            continue
        p = _ep_parse_full(r.text)
        hit = any(w in url.lower() for w in words) or url in titles
        if hit and any(any(x["kind"] not in ("hidden", "submit", "button", "image", "reset")
                           and x.get("name") for x in f["fields"]) for f in p.forms):
            if all(r.url != u for u, _t in found):
                found.append((r.url, titles.get(url) or r.url.split("/PRESENTATION/")[-1]))
        hits, rest = [], []
        for tag, href, title in p.links:
            full = _urljoin(r.url, href)
            if not _ep_same_host(full, base) or full in seen:
                continue
            low = (href + " " + title).lower()
            if any(k in low for k in EP_WC_BLOCK):
                continue
            if any(w in low for w in words):
                if title.strip() and full not in titles:
                    titles[full] = " ".join(title.split())[:60]
                titles.setdefault(full, "")
                hits.append(full)
            elif tag in ("frame", "iframe") or any(k in low for k in (
                    "menu", "advanced", "top", "index", "basic", "setting")):
                rest.append(full)
        todo = hits + todo + rest + _ep_redirects(r.text, r.url, base, seen)
    return found, len(seen)


def ep_wc_edit_forms(html):
    """Formulare einer Seite mit aenderbaren Feldern (ohne Anmelde-/Abmeldeformulare)."""
    p = _ep_parse_full(html)
    out = []
    for f in p.forms:
        act = (f.get("action") or "").lower()
        if any(k in act for k in ("logout", "logoff", "lang", "search")):
            continue
        if sum(1 for x in f["fields"] if x["kind"] == "password") == 1 and \
                len([x for x in f["fields"] if x["kind"] not in ("hidden", "submit", "button")]) <= 2:
            continue                                      # Anmeldeformular
        if any(x["kind"] not in ("hidden", "submit", "button", "image", "reset") and x.get("name")
               for x in f["fields"]):
            out.append(f)
    return out


# ---------------------------------------------------------------------------
#  Wartung ueber Epson Remote-Modus (v1.7.2 - korrigiert)
#  Bytefolgen 1:1 wie epson_escp2 / epson_print_conf (Ircama), die mit
#  Epson-Netzwerkdruckern nachweislich funktionieren. Versand als LPR-Job
#  (RFC 1179, Port 515, Queue "PASSTHRU") - NICHT roh an 9100 (v1.7.1-Fehler:
#  der WF-7830 hat die rohen Daten an 9100 ignoriert).
# ---------------------------------------------------------------------------
EP_EXIT_PACKET = b"\x00\x00\x00\x1b\x01@EJL 1284.4\n@EJL     \n"
EP_INIT = b"\x1b@"
EP_REMOTE_ON = EP_INIT + EP_INIT + b"\x1b(R\x08\x00\x00REMOTE1"
EP_REMOTE_OFF = b"\x1b\x00\x00\x00"


def ep_rcmd(cmd, args=b""):
    """Remote-Kommando: 2 Zeichen + Laenge (LE16) + Parameter."""
    return cmd.encode("ascii") + struct.pack("<H", len(args)) + bytes(args)


EP_JOB_END = ep_rcmd("JE", b"\x00")


def ep_rcmd_time():
    now = dt.datetime.now()
    return ep_rcmd("TI", b"\x00" + now.year.to_bytes(2, "big")
                   + bytes([now.month, now.day, now.hour, now.minute, now.second]))


def ep_seq_nozzle(variant=0):
    nc = ep_rcmd("NC", b"\x00\x00" if variant == 0 else b"\x00\x10")
    return EP_EXIT_PACKET + EP_REMOTE_ON + nc + EP_REMOTE_OFF + EP_JOB_END


def ep_seq_clean(group=0, power=False):
    g = (group | 0x10) if power else group
    return (EP_EXIT_PACKET + EP_REMOTE_ON + ep_rcmd_time()
            + ep_rcmd("CH", b"\x00" + bytes([g])) + EP_REMOTE_OFF
            + EP_REMOTE_ON + EP_JOB_END + EP_REMOTE_OFF)


def ep_seq_versioninfo():
    return (EP_EXIT_PACKET + EP_REMOTE_ON + ep_rcmd("VI", b"\x00\x00")
            + EP_REMOTE_OFF + EP_JOB_END)


def ep_lpr_send(ip, data, queue="PASSTHRU", timeout=10.0, label="StudioControlApp"):
    """Minimaler LPR-Client (RFC 1179) wie pyprintlpr. -> (ok, msg)"""
    host = (socket.gethostname() or "studio")[:31].replace(" ", "_")
    job = int(time.time()) % 1000
    cfn = "cfA%03d%s" % (job, host)
    dfn = "dfA%03d%s" % (job, host)
    ctrl = ("H%s\nP%s\nJ%s\nN%s\nl%s\nU%s\n" % (host, "studio", label, label, dfn, dfn)
            ).encode("ascii", "replace")
    stage = {"data": False}
    try:
        with socket.create_connection((ip, 515), timeout=timeout) as s:
            def cmd(b):
                s.sendall(b)
                r = s.recv(1)
                if r != b"\x00":
                    raise RuntimeError("LPR abgelehnt (Antwort %r)" % r)
            cmd(b"\x02" + queue.encode("ascii") + b"\n")
            cmd(b"\x02%d %s\n" % (len(ctrl), cfn.encode("ascii")))
            cmd(ctrl + b"\x00")
            cmd(b"\x03%d %s\n" % (len(data), dfn.encode("ascii")))
            stage["data"] = True
            cmd(data + b"\x00")
        return True, "LPR-Job (%d Bytes) an %s:515 angenommen." % (len(data), ip)
    except Exception as e:
        if stage["data"]:
            # v1.8.0: Daten evtl. schon beim Drucker -> kein zweiter Sendeweg
            return False, "UNSICHER: LPR-Daten gesendet, Bestaetigung fehlt (%s)" % e
        return False, "LPR-Fehler an %s:515: %s" % (ip, e)


def ep_ipp_print_raw(ip, data, base_path="/ipp/print", tls=False, admin_pw=""):
    """Sendet rohe Epson-Daten als IPP Print-Job (application/octet-stream,
    Port 631). Braucht weder LPR noch RAW 9100. -> (ok, msg)"""
    res = ep_ipp_op_auto(ip, "Print-Job", base_path, tls, admin_pw=admin_pw,
                         document=data, timeout=15)
    jobs = res.get("jobs") or []
    jid = (" als Job %s" % jobs[0].get("job-id")) if jobs and jobs[0].get("job-id") else ""
    if res.get("ok"):
        return True, "IPP-Job angenommen%s (%d Bytes)%s" % (
            jid, len(data), ("  [%s]" % res["via"]) if res.get("via") else "")
    return False, "IPP Print-Job: %s" % res.get("msg")


def ep_maint_send(ip, data, transport="auto", ipp_kw=None):
    """transport: lpr | raw | ipp | auto (LPR -> IPP -> RAW). -> (ok, msg)"""
    ipp_kw = ipp_kw or {}
    if transport == "raw":
        return ep_raw_send(ip, data)
    if transport == "lpr":
        return ep_lpr_send(ip, data)
    if transport == "ipp":
        return ep_ipp_print_raw(ip, data, **ipp_kw)
    msgs = []
    for name, fn in (("LPR 515", lambda: ep_lpr_send(ip, data)),
                     ("IPP 631", lambda: ep_ipp_print_raw(ip, data, **ipp_kw)),
                     ("RAW 9100", lambda: ep_raw_send(ip, data))):
        ok, msg = fn()
        if ok:
            return True, ("%s: %s" % (name, msg)) + (
                ("  (vorher: %s)" % " | ".join(msgs)) if msgs else "")
        msgs.append("%s: %s" % (name, msg))
        if "UNSICHER" in (msg or ""):
            # Befehl ist vermutlich angekommen - nicht doppelt reinigen
            return False, " | ".join(msgs) + "  -> kein weiterer Sendeweg (Doppel-Ausfuehrung vermeiden)"
    return False, " | ".join(msgs)


# ---------------------------------------------------------------------------
#  EPSON-CTRL ueber SNMP: "st" = Druckerstatus (@BDC ST2), ohne Modell-Key.
#  OID 1.3.6.1.4.1.1248.1.2.2.44.1.1.2.1 + Bytes des Kommandos.
# ---------------------------------------------------------------------------
EP_CTRL_OID = "1.3.6.1.4.1.1248.1.2.2.44.1.1.2.1"


def ep_ctrl_oid(cmd, payload):
    return EP_CTRL_OID + "." + ".".join(str(b) for b in ep_rcmd(cmd, bytes(payload)))


def ep_snmp_get_raw(ip, community, oid, timeout=3, retries=1):
    """SNMP-GET, liefert die rohen Bytes (OctetString). Wirft bei Fehler."""
    if not EP_HAVE_SNMP:
        raise RuntimeError("pysnmp nicht installiert")

    def conv(vbs):
        val = vbs[0][1]
        try:
            return bytes(val.asOctets())
        except Exception:
            return bytes(str(val), "latin-1", "replace")
    if EP_SNMP_MODE == "async7":
        async def _a():
            tgt = await _Udp.create((ip, 161), timeout=timeout, retries=retries)
            ei, es, ex, vbs = await _snmp_get_cmd(
                _Eng(), _Comm(community, mpModel=1), tgt, _Ctx(), _OT(_OID(oid)))
            if ei or es:
                raise RuntimeError(str(ei) if ei else es.prettyPrint())
            return conv(vbs)
        return ep_run_async(_a())
    it = _snmp_get_cmd(_Eng(), _Comm(community, mpModel=1),
                       _Udp((ip, 161), timeout=timeout, retries=retries),
                       _Ctx(), _OT(_OID(oid)))
    ei, es, ex, vbs = next(it)
    if ei or es:
        raise RuntimeError(str(ei) if ei else es.prettyPrint())
    return conv(vbs)


EP_ST_STATUS = {0x00: "Fehler", 0x01: "Selbstdruck", 0x02: "beschaeftigt",
                0x03: "wartet", 0x04: "bereit", 0x05: "pausiert", 0x07: "Reinigung laeuft",
                0x08: "nicht initialisiert", 0x0A: "faehrt herunter",
                0x0F: "Duesentest laeuft", 0x11: "Tinte wird geladen"}
EP_ST_ERROR = {0x00: "schwerer Fehler", 0x01: "andere Schnittstelle aktiv",
               0x02: "Abdeckung offen", 0x04: "Papierstau", 0x05: "Tinte leer",
               0x06: "Papier leer", 0x0C: "Papierformat/-typ/-weg falsch",
               0x10: "Resttintenkissen voll (Service)", 0x12: "Doppeleinzug",
               0x1A: "Patronenabdeckung offen", 0x22: "Wartungsbox fehlt",
               0x25: "hintere Abdeckung offen", 0x2B: "Fachabdeckung offen",
               0x36: "Wartungsbox-Abdeckung offen", 0x37: "Scanner/Frontabdeckung offen",
               0x41: "Wartung erforderlich", 0x47: "Drucken gesperrt",
               0x4A: "Wartungsbox fast voll"}
EP_ST_WARN = {0x10: "Tinte niedrig (Schwarz/Gelb)", 0x11: "Tinte niedrig (Magenta)",
              0x12: "Tinte niedrig (Gelb/Cyan)", 0x13: "Tinte niedrig (Cyan)",
              0x44: "Schwarzdruck-Modus", 0x51: "Reinigung gesperrt (Cyan)",
              0x52: "Reinigung gesperrt (Magenta)", 0x53: "Reinigung gesperrt (Gelb)",
              0x54: "Reinigung gesperrt (Schwarz)"}
EP_ST_INK = {0x00: "Schwarz", 0x01: "Cyan", 0x02: "Magenta", 0x03: "Gelb"}


def ep_parse_st2(data):
    """Dekodiert die @BDC-ST2-Statusantwort (Auszug, deutsch). -> dict"""
    p = data.find(b"BDC ST2\r\n")
    if p < 0:
        raise ValueError("keine BDC-ST2-Antwort")
    buf = data[p + 9:]
    ln = int.from_bytes(buf[:2], "little")
    buf = buf[2:2 + ln]
    out = {}
    while len(buf) >= 2:
        ft, l = buf[0], buf[1]
        it = buf[2:2 + l]
        buf = buf[2 + l:]
        if len(it) != l:
            break
        if ft == 0x01 and l:
            out["Status"] = EP_ST_STATUS.get(it[0], "Code 0x%02X" % it[0])
            out["_status_code"] = it[0]
        elif ft == 0x02 and l:
            out["Fehler"] = EP_ST_ERROR.get(it[0], "Code 0x%02X" % it[0])
        elif ft == 0x04:
            out["Warnungen"] = ", ".join(EP_ST_WARN.get(x, "Code 0x%02X" % x) for x in it)
        elif ft == 0x0C and l:
            out["Reinigungszeit"] = "%d s" % int.from_bytes(it, "little", signed=True)
        elif ft == 0x0F and l:
            step = it[0] or 3
            inks = []
            for o in range(1, l - 2, step):
                inks.append("%s %d%%" % (EP_ST_INK.get(it[o + 1], "Farbe %d" % it[o + 1]),
                                         it[o + 2]))
            out["Tinte"] = ", ".join(inks)
        elif ft == 0x35 and l:
            out["Papierstau"] = {0: "kein Stau", 1: "Stau am Ausgang",
                                 2: "Stau im Einzug", 0x80: "kein Papier im Einzug"
                                 }.get(it[0], "Code 0x%02X" % it[0])
        elif ft == 0x36 and l == 20:
            v = [int.from_bytes(it[i:i + 4], "little", signed=True) for i in range(0, 20, 4)]
            names = ("normal", "Seiten", "Farbe", "s/w", "leer")
            parts = ["%s %d" % (n, x) for n, x in zip(names, v) if x >= 0]
            out["Blattzaehler"] = ", ".join(parts) if parts else "-"
        elif ft == 0x37 and l >= 2:
            nb = it[0] if it[0] in (1, 2) else 1
            boxes = []
            for i in range(1, l, nb):
                boxes.append({0: "nicht voll", 1: "fast voll", 2: "VOLL"}.get(
                    it[i], "Code %d" % it[i]))
            out["Wartungsbox"] = ", ".join(boxes)
        elif ft == 0x3D and l:
            out["Schnittstelle"] = "bereit fuer Daten" if it[0] == 0 else "nimmt keine Daten an"
        elif ft in (0x1F, 0x40):
            try:
                out["Seriennummer"] = it.decode("ascii").strip("\x00 ")
            except Exception:
                pass
    return out


def ep_get_status(ip, community="public", timeout=3):
    raw = ep_snmp_get_raw(ip, community, ep_ctrl_oid("st", [1]), timeout=timeout)
    return ep_parse_st2(raw)


# ---------------------------------------------------------------------------
#  Mini-IPP-Client (ohne pyipp) fuer Druckersteuerung:
#  Get-Jobs, Cancel-Job, Cancel-Jobs/Purge-Jobs, Pause/Resume-Printer,
#  Identify-Printer. HTTP POST application/ipp an <ip>:631<pfad>.
# ---------------------------------------------------------------------------
EP_IPP_OP = {
    "Get-Jobs": 0x000A, "Cancel-Job": 0x0008, "Pause-Printer": 0x0010,
    "Resume-Printer": 0x0011, "Purge-Jobs": 0x0012, "Cancel-Jobs": 0x0038,
    "Identify-Printer": 0x003C, "Print-Job": 0x0002,
}
EP_IPP_STATUS = {
    0x0000: "OK", 0x0001: "OK (Attribute ignoriert)", 0x0400: "Bad Request",
    0x0401: "verboten", 0x0402: "nicht authentifiziert", 0x0403: "nicht autorisiert",
    0x0404: "nicht moeglich", 0x0406: "nicht gefunden", 0x0501: "nicht unterstuetzt",
    0x0503: "Service nicht verfuegbar", 0x0507: "Drucker busy",
}
EP_JOB_STATE = {3: "wartet", 4: "angehalten", 5: "druckt", 6: "gestoppt",
                7: "abgebrochen", 8: "abgebrochen (Fehler)", 9: "fertig"}


def _ipp_attr(tag, name, value):
    if isinstance(value, str):
        value = value.encode("utf-8")
    nb = name.encode("ascii")
    return bytes([tag]) + struct.pack(">H", len(nb)) + nb + struct.pack(">H", len(value)) + value


def _ipp_parse(data):
    """-> (status_code, op_attrs dict, [job dicts])"""
    if len(data) < 8:
        raise ValueError("IPP-Antwort zu kurz")
    status = struct.unpack(">H", data[2:4])[0]
    i = 8
    groups = []
    cur = None
    last = None
    while i < len(data):
        tag = data[i]; i += 1
        if tag < 0x10:
            if tag == 0x03:
                break
            cur = {"_tag": tag}
            groups.append(cur)
            continue
        nl = struct.unpack(">H", data[i:i + 2])[0]; i += 2
        name = data[i:i + nl].decode("utf-8", "replace"); i += nl
        vl = struct.unpack(">H", data[i:i + 2])[0]; i += 2
        raw = data[i:i + vl]; i += vl
        if tag in (0x21, 0x23) and vl == 4:
            val = struct.unpack(">i", raw)[0]
        elif tag == 0x22 and vl == 1:
            val = bool(raw[0])
        else:
            val = raw.decode("utf-8", "replace")
        if cur is None:
            cur = {"_tag": 0}
            groups.append(cur)
        if name:
            last = name
            cur[name] = val
        elif last:
            prev = cur.get(last)
            cur[last] = (prev if isinstance(prev, list) else [prev]) + [val]
    ops = next((g for g in groups if g["_tag"] == 0x01), {})
    jobs = [g for g in groups if g["_tag"] == 0x02]
    return status, ops, jobs


def ep_ipp_op(ip, op_name, base_path="/ipp/print", tls=False, job_id=None,
              admin_pw="", timeout=6, extra=b"", document=None,
              doc_format="application/octet-stream", job_name="StudioControlApp"):
    """Fuehrt eine IPP-Operation aus. -> dict(ok, status, msg, jobs)"""
    if requests is None:
        return dict(ok=False, status=None, msg="Modul 'requests' fehlt", jobs=[])
    op = EP_IPP_OP[op_name]
    uri = "%s://%s:631%s" % ("ipps" if tls else "ipp", ip, base_path)
    body = struct.pack(">BBHI", 2, 0, op, int(time.time()) & 0x7FFFFFFF)
    body += b"\x01"
    body += _ipp_attr(0x47, "attributes-charset", "utf-8")
    body += _ipp_attr(0x48, "attributes-natural-language", "de")
    body += _ipp_attr(0x45, "printer-uri", uri)
    body += _ipp_attr(0x42, "requesting-user-name", "StudioControlApp")
    if job_id is not None:
        body += _ipp_attr(0x21, "job-id", struct.pack(">i", int(job_id)))
    if op_name == "Get-Jobs":
        body += _ipp_attr(0x44, "which-jobs", "not-completed")
        first = True
        for a in ("job-id", "job-name", "job-state", "job-originating-user-name",
                  "job-k-octets", "time-at-creation"):
            body += _ipp_attr(0x44, "requested-attributes" if first else "", a)
            first = False
    if op_name == "Get-Printer-Attributes":
        body += _ipp_attr(0x44, "requested-attributes", "all")     # v1.19.0
    if op_name == "Print-Job":
        body += _ipp_attr(0x42, "job-name", job_name)
        body += _ipp_attr(0x49, "document-format", doc_format)
    body += extra
    body += b"\x03"
    if document is not None:
        body += document
    url = "%s://%s:631%s" % ("https" if tls else "http", ip, base_path)
    hdr = {"Content-Type": "application/ipp"}
    # v1.7.7: mit Admin-Passwort IMMER als Admin (Digest antwortet nur auf 401,
    # stoert also nicht, wenn der Drucker keine Anmeldung verlangt)
    auths = [None]
    if admin_pw:
        try:
            from requests.auth import HTTPDigestAuth as _DA
            auths = [_DA("admin", admin_pw), ("admin", admin_pw), None]
        except Exception:
            auths = [("admin", admin_pw), None]
    last_http = None
    for au in auths:
        try:
            r = requests.post(url, data=body, headers=hdr, auth=au, timeout=timeout, verify=False)
        except Exception as e:
            return dict(ok=False, status=None, msg="Netzfehler: %s" % _short(e), jobs=[])
        last_http = r.status_code
        if r.status_code == 401:
            continue
        if r.status_code != 200:
            return dict(ok=False, status=None, msg="HTTP %s" % r.status_code, jobs=[])
        try:
            st, ops, jobs = _ipp_parse(r.content)
        except Exception as e:
            return dict(ok=False, status=None, msg="Antwort unlesbar: %s" % e, jobs=[])
        txt = EP_IPP_STATUS.get(st, "0x%04X" % st)
        smsg = ops.get("status-message")
        if smsg:
            txt += " - %s" % smsg
        out = dict(ok=st < 0x0100, status=st, msg=txt, jobs=jobs)
        if op_name == "Get-Printer-Attributes":                     # v1.19.0
            try:
                out["printer"] = next((g for t, g in _ipp_parse_groups(r.content)[1] if t == 0x04), {})
            except Exception:
                out["printer"] = {}
        return out
    return dict(ok=False, status=None,
                msg="HTTP %s - Anmeldung noetig (Admin-Passwort im Reiter Einstellungen)" % last_http,
                jobs=[])


_EP_IPP_OK = {}   # ip -> (base_path, tls) der zuletzt funktionierenden Kombination


def ep_ipp_op_auto(ip, op_name, base_path="/ipp/print", tls=False, **kw):
    """Wie ep_ipp_op, probiert aber bei Netz-/HTTP-Fehlern automatisch
    HTTP/HTTPS und die ueblichen Epson-Pfade. Merkt sich die Kombination."""
    combos = []
    if ip in _EP_IPP_OK:
        combos.append(_EP_IPP_OK[ip])
    for pth in (base_path, "/ipp/print", "/ipp", "/"):
        for t in (tls, not tls):
            if (pth, t) not in combos:
                combos.append((pth, t))
    res = None
    net_err = 0
    for pth, t in combos:
        res = ep_ipp_op(ip, op_name, pth, t, **kw)
        m = (res.get("msg") or "")
        ml = m.lower()
        refused = any(k in ml for k in ("refused", "10061", "errno 111", "verweigert",
                                        "no route", "unreachable", "getaddrinfo", "name or service",
                                        "ssl", "certificate", "wrong version", "handshake"))
        if op_name == "Print-Job" and m.startswith("Netzfehler") and not refused:
            # v1.9.3: jeder Netzfehler NACH dem Verbindungsaufbau (Timeout, Abbruch, Reset)
            # kann bedeuten, dass der Job schon angekommen ist
            # v1.8.0: Job evtl. schon angenommen -> nicht mit anderem Pfad/TLS wiederholen
            res["msg"] = "UNSICHER: " + m
            return res
        if m.startswith("Netzfehler"):
            net_err += 1
            if net_err >= 2:        # HTTP und HTTPS nicht erreichbar -> Abbruch
                return res
            continue
        if res.get("status") is not None:      # IPP-Antwort erhalten (auch Fehlercode)
            _EP_IPP_OK[ip] = (pth, t)
            res["via"] = "%s://%s:631%s" % ("ipps" if t else "ipp", ip, pth)
            return res
        if "Anmeldung" in (res.get("msg") or ""):
            return res
    return res


def ep_parse_hex(text):
    cleaned = (text.replace("0x", " ").replace(",", " ")
               .replace("\n", " ").replace("\t", " "))
    tokens = cleaned.split()
    joined = "".join(tokens)
    if len(joined) % 2 != 0:
        raise ValueError("Ungerade Anzahl Hex-Ziffern.")
    return bytes.fromhex(joined)


def ep_color_for(name):
    if not name:
        return "#6B7685"
    s = str(name).strip().lower()
    if s.startswith("#") and len(s) in (4, 7):
        return s
    for key, hexv in EP_COLOR_MAP.items():
        if key in s:
            return hexv
    return "#6B7685"


def ep_fmt_uptime(seconds):
    try:
        seconds = int(seconds)
    except Exception:
        return "n/a"
    d, rem = divmod(seconds, 86400)
    h, rem = divmod(rem, 3600)
    m, _ = divmod(rem, 60)
    if d:
        return "%dd %dh %dm" % (d, h, m)
    if h:
        return "%dh %dm" % (h, m)
    return "%dm" % m


def _ep_snmp_status_text(status, errstate):
    m = {"1": "other", "2": "unbekannt", "3": "bereit",
         "4": "druckt", "5": "aufwaermen"}
    parts = []
    if status not in (None, "", "-"):
        parts.append(m.get(str(status), "Status %s" % status))
    b = None
    if errstate not in (None, "", "-"):
        s = str(errstate).strip()
        try:
            if s.lower().startswith("0x"):
                hexs = s[2:]
                b = int(hexs[:2], 16) if hexs else 0
            elif s:
                b = ord(s[0])
        except Exception:
            b = None
    if b:
        flags = [(0x40, "kein Papier"), (0x80, "wenig Papier"),
                 (0x10, "keine Tinte"), (0x20, "wenig Tinte"),
                 (0x08, "Klappe offen"), (0x04, "Papierstau"),
                 (0x02, "offline"), (0x01, "Service noetig")]
        for bit, txt in flags:
            if b & bit:
                parts.append(txt)
    return "  ".join(parts)


def ep_run_async(coro):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        try:
            pending = asyncio.all_tasks(loop)
            for t in pending:
                t.cancel()
            if pending:
                loop.run_until_complete(
                    asyncio.gather(*pending, return_exceptions=True))
        except Exception:
            pass
        try:
            loop.run_until_complete(loop.shutdown_asyncgens())
        except Exception:
            pass
        asyncio.set_event_loop(None)
        loop.close()


async def _ep_ipp_fetch(host, port, base_path, tls):
    async with IPP(host=host, port=port, base_path=base_path,
                   tls=tls, verify_ssl=False) as ipp:
        return await ipp.printer()


# ---------------------------------------------------------------------------
# v1.19.0  DRUCK-EINSTELLUNGEN (IPP): Faehigkeiten lesen (Get-Printer-Attributes)
#  und Dateien mit allen Druck-Optionen drucken (Print-Job mit Job-Attributen).
# ---------------------------------------------------------------------------
EP_IPP_OP["Get-Printer-Attributes"] = 0x000B

EP_PR_SIDES = {"one-sided": "einseitig", "two-sided-long-edge": "beidseitig (lange Kante)",
               "two-sided-short-edge": "beidseitig (kurze Kante)"}
EP_PR_COLOR = {"color": "Farbe", "monochrome": "Schwarzweiss", "auto": "Automatisch",
               "process-monochrome": "Schwarzweiss (aus Farbe)", "bi-level": "Schwarzweiss 1 Bit",
               "highlight": "Hervorhebung"}
EP_PR_QUALITY = {3: "Entwurf", 4: "Normal", 5: "Hoch"}
EP_PR_ORIENT = {3: "Hochformat", 4: "Querformat", 5: "Querformat gedreht", 6: "Hochformat gedreht",
                7: "Automatisch"}
EP_PR_SCALING = {"auto": "Automatisch", "auto-fit": "Automatisch einpassen", "fill": "Seite fuellen",
                 "fit": "Einpassen", "none": "Originalgroesse"}
EP_PR_SOURCE = {"auto": "Automatisch", "main": "Papierkassette (Fach 1)", "alternate": "Papierkassette 2",
                "tray-1": "Fach 1", "tray-2": "Fach 2", "tray-3": "Fach 3", "by-pass-tray": "Einzelblatteinzug",
                "rear": "Hinterer Einzug", "manual": "Manuelle Zufuhr", "top": "oben", "bottom": "unten",
                "main-roll": "Rolle", "disc": "CD/DVD"}
EP_PR_TYPE = {"stationery": "Normalpapier", "stationery-letterhead": "Briefpapier",
              "stationery-heavyweight": "Dickes Papier", "stationery-lightweight": "Duennes Papier",
              "stationery-coated": "Beschichtetes Papier", "stationery-inkjet": "Inkjet-Papier",
              "stationery-recycled": "Recyclingpapier", "photographic": "Fotopapier",
              "photographic-glossy": "Fotopapier glaenzend", "photographic-high-gloss": "Fotopapier hochglaenzend",
              "photographic-semi-gloss": "Fotopapier seidenmatt", "photographic-satin": "Fotopapier Satin",
              "photographic-matte": "Fotopapier matt", "envelope": "Umschlag", "labels": "Etiketten",
              "cardstock": "Karton", "transparency": "Folie", "auto": "Automatisch",
              "com.epson-plain-paper": "Normalpapier (Epson)"}
EP_PR_FMT_EXT = {"application/pdf": (".pdf",), "image/jpeg": (".jpg", ".jpeg"), "image/png": (".png",),
                 "image/pwg-raster": (".pwg",), "image/urf": (".urf",), "text/plain": (".txt",),
                 "image/tiff": (".tif", ".tiff"), "application/postscript": (".ps",)}
EP_PR_DEFAULT_OPTS = {"media": "", "source": "", "type": "", "sides": "", "color": "", "quality": "",
                      "orient": "", "scaling": "", "res": "", "bin": "", "copies": "1"}


def _ipp_parse_groups(data):
    """IPP-Antwort -> (status, [(gruppen-tag, {name: [werte]})]). Collections werden
    uebersprungen (nur ihr Name bleibt), rangeOfInteger/resolution als Tupel."""
    if len(data) < 8:
        raise ValueError("IPP-Antwort zu kurz")
    status = struct.unpack(">H", data[2:4])[0]
    i, groups, cur, last, depth = 8, [], None, None, 0
    while i < len(data):
        tag = data[i]
        i += 1
        if tag < 0x10 and depth == 0:
            if tag == 0x03:
                break
            cur = {}
            groups.append((tag, cur))
            last = None
            continue
        nl = struct.unpack(">H", data[i:i + 2])[0]; i += 2
        name = data[i:i + nl].decode("utf-8", "replace"); i += nl
        vl = struct.unpack(">H", data[i:i + 2])[0]; i += 2
        raw = data[i:i + vl]; i += vl
        if cur is None:
            cur = {}
            groups.append((0, cur))
        if tag == 0x34:                               # begCollection
            if depth == 0:
                if name:
                    last = name
                    cur[name] = ["(Sammlung)"]
                elif last:
                    cur[last].append("(Sammlung)")
            depth += 1
            continue
        if tag == 0x37:                               # endCollection
            depth = max(0, depth - 1)
            continue
        if depth:
            continue
        if tag in (0x21, 0x23) and vl == 4:
            val = struct.unpack(">i", raw)[0]
        elif tag == 0x22 and vl == 1:
            val = bool(raw[0])
        elif tag == 0x33 and vl == 8:
            val = struct.unpack(">ii", raw)
        elif tag == 0x32 and vl == 9:
            val = struct.unpack(">iib", raw)
        elif tag in (0x10, 0x12, 0x13):
            val = None
        else:
            val = raw.decode("utf-8", "replace")
        if name:
            last = name
            cur[name] = [val]
        elif last:
            cur.setdefault(last, []).append(val)
    return status, groups


def ep_media_text(k):
    """PWG-Papiername -> Anzeige (iso_a4_210x297mm -> 'A4  210 x 297 mm')."""
    k = str(k or "")
    m = re.match(r"^[a-z]+_(.+?)_(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)(mm|in)$", k)
    if not m:
        return k
    nm, w, h, u = m.group(1), float(m.group(2)), float(m.group(3)), m.group(4)
    if u == "in":
        w, h = w * 25.4, h * 25.4
    nice = {"a4": "A4", "a5": "A5", "a6": "A6", "a3": "A3", "b5": "B5", "letter": "Letter", "legal": "Legal",
            "index-4x6": "Foto 10 x 15", "5x7": "Foto 13 x 18", "photo-l": "Foto L", "hagaki": "Postkarte",
            "number-10": "Umschlag #10", "dl": "Umschlag DL", "c6": "Umschlag C6", "c5": "Umschlag C5",
            "executive": "Executive", "govt-letter": "Letter (8 x 10)", "8x10": "8 x 10 Zoll"}.get(nm, nm.upper())
    return "%s  %.0f x %.0f mm" % (nice, w, h)


def ep_media_dims(k):
    """PWG-Papiername -> (x, y) in 1/100 mm oder None."""
    m = re.match(r"^.+_(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)(mm|in)$", str(k or ""))
    if not m:
        return None
    f = 100.0 if m.group(3) == "mm" else 2540.0
    return int(round(float(m.group(1)) * f)), int(round(float(m.group(2)) * f))


def ep_print_caps_from_attrs(a):
    """Printer-Attribute (dict name -> [werte]) -> Faehigkeiten fuer die Oberflaeche."""
    def L(n):
        return [v for v in (a.get(n) or []) if v not in (None, "")]

    def D(n):
        v = L(n + "-default")
        return v[0] if v else ""
    cr = L("copies-supported")
    caps = {
        "model": (L("printer-make-and-model") or [""])[0], "name": (L("printer-name") or [""])[0],
        "formats": [f for f in L("document-format-supported") if f != "application/octet-stream"],
        "media": L("media-supported"), "source": L("media-source-supported"), "type": L("media-type-supported"),
        "sides": L("sides-supported"), "color": L("print-color-mode-supported"),
        "quality": [int(q) for q in L("print-quality-supported") if isinstance(q, int)],
        "orient": [int(q) for q in L("orientation-requested-supported") if isinstance(q, int)],
        "scaling": L("print-scaling-supported"), "bin": L("output-bin-supported"),
        "res": [list(r[:2]) for r in L("printer-resolution-supported") if isinstance(r, tuple)],
        "copies_max": int(cr[0][1]) if cr and isinstance(cr[0], tuple) else 1,
        "default": {"media": D("media"), "source": "", "type": "", "sides": D("sides"),
                    "color": D("print-color-mode"), "quality": str(D("print-quality")),
                    "orient": str(D("orientation-requested")), "scaling": D("print-scaling"),
                    "res": "", "bin": D("output-bin"), "copies": str(D("copies") or 1)},
        "fallback": False,
    }
    dr = L("printer-resolution-default")
    if dr and isinstance(dr[0], tuple):
        caps["default"]["res"] = "%dx%d" % dr[0][:2]
    return caps


def ep_print_caps(ip, base_path="/ipp/print", tls=False, admin_pw="", timeout=6):
    """-> (caps, msg). caps None bei Fehler."""
    res = ep_ipp_op_auto(ip, "Get-Printer-Attributes", base_path, tls, admin_pw=admin_pw, timeout=timeout)
    attrs = res.get("printer") or {}
    if not res.get("ok") or not attrs:
        return None, res.get("msg") or "keine Antwort"
    caps = ep_print_caps_from_attrs(attrs)
    caps["via"] = res.get("via", "")
    return caps, res.get("msg") or "OK"


def _ipp_int(tag, name, v):
    return _ipp_attr(tag, name, struct.pack(">i", int(v)))


def ep_print_job_attrs(o, caps):
    """Druck-Optionen -> Job-Attribute (eigene Gruppe 0x02) fuer Print-Job."""
    b = b"\x02"
    try:
        n = max(1, min(int(caps.get("copies_max") or 1), int(str(o.get("copies") or 1))))
    except Exception:
        n = 1
    if n > 1:
        b += _ipp_int(0x21, "copies", n)
    for key, name in (("sides", "sides"), ("color", "print-color-mode"), ("scaling", "print-scaling"),
                      ("bin", "output-bin")):
        v = o.get(key) or ""
        if v and v in (caps.get(key) or []):
            b += _ipp_attr(0x44, name, v)
    for key, name in (("quality", "print-quality"), ("orient", "orientation-requested")):
        v = str(o.get(key) or "")
        if v.isdigit() and int(v) in (caps.get(key) or []):
            b += _ipp_int(0x23, name, int(v))
    r = str(o.get("res") or "")
    if "x" in r and [int(p) for p in r.split("x")[:2]] in (caps.get("res") or []):
        x, y = [int(p) for p in r.split("x")[:2]]
        b += _ipp_attr(0x32, "printer-resolution", struct.pack(">iib", x, y, 3))
    media, src, typ = o.get("media") or "", o.get("source") or "", o.get("type") or ""
    src = src if src in (caps.get("source") or []) else ""
    typ = typ if typ in (caps.get("type") or []) else ""
    media = media if media in (caps.get("media") or []) else ""
    if src or typ:
        b += _ipp_attr(0x34, "media-col", b"")
        dims = ep_media_dims(media) if media else None
        if dims:
            b += _ipp_attr(0x4A, "", "media-size") + _ipp_attr(0x34, "", b"")
            b += _ipp_attr(0x4A, "", "x-dimension") + _ipp_int(0x21, "", dims[0])
            b += _ipp_attr(0x4A, "", "y-dimension") + _ipp_int(0x21, "", dims[1])
            b += _ipp_attr(0x37, "", b"")
        if src:
            b += _ipp_attr(0x4A, "", "media-source") + _ipp_attr(0x44, "", src)
        if typ:
            b += _ipp_attr(0x4A, "", "media-type") + _ipp_attr(0x44, "", typ)
        b += _ipp_attr(0x37, "", b"")
    elif media:
        b += _ipp_attr(0x44, "media", media)
    return b


def ep_test_pdf(lines):
    """Kleine Testseite als PDF (A4, Helvetica) ohne Zusatzbibliothek."""
    def esc(t):
        t = t.encode("latin-1", "replace").decode("latin-1")
        return t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    y, ops = 780, ["BT /F1 22 Tf 60 %d Td (%s) Tj ET" % (800, esc(lines[0]))]
    for t in lines[1:]:
        y -= 22
        ops.append("BT /F1 12 Tf 60 %d Td (%s) Tj ET" % (y, esc(t)))
    ops.append("0.04 0.52 1 rg 60 %d 475 6 re f" % (y - 30))
    for k, col in enumerate(("0 1 1 rg", "1 0 1 rg", "1 1 0 rg", "0 0 0 rg")):
        ops.append("%s %d %d 100 100 re f" % (col, 60 + k * 125, y - 160))
    stream = "\n".join(ops).encode("latin-1")
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> "
            b"/Contents 5 0 R >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
            b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream"]
    out, offs = b"%PDF-1.4\n", []
    for n, o in enumerate(objs, 1):
        offs.append(len(out))
        out += b"%d 0 obj\n" % n + o + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    out += b"".join(b"%010d 00000 n \n" % o for o in offs)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)
    return out


EP_WC_PRINT_WORDS = ("print", "druck", "paper", "papier", "media", "tray", "source", "fach", "power",
                     "energ", "sleep", "ruhe", "sound", "ton", "panel", "bedienfeld", "display", "date",
                     "datum", "time", "zeit", "quiet", "leise", "eco", "language", "sprache", "airprint",
                     "ipp", "pdl", "setting", "einstell")


def ep_ipp_query(ip, base_path="/ipp/print", tls=False, port=631):
    if not EP_HAVE_IPP:
        return {"error": "pyipp nicht installiert"}
    paths = [base_path]
    for p in ("/ipp/print", "/", "/ipp/", "/ipp/printer"):
        if p not in paths:
            paths.append(p)
    tls_order = [tls, not tls]
    printer = None
    last_err = None
    used_path = base_path
    used_tls = tls
    for use_tls in tls_order:
        for p in paths:
            try:
                printer = ep_run_async(_ep_ipp_fetch(ip, port, p, use_tls))
                used_path = p
                used_tls = use_tls
                break
            except Exception as e:
                last_err = str(e)
                printer = None
                continue
        if printer is not None:
            break
    if printer is None:
        return {"error": last_err or "IPP nicht erreichbar"}
    info = getattr(printer, "info", None)
    state = getattr(printer, "state", None)
    markers = getattr(printer, "markers", []) or []
    out = {
        "name": getattr(info, "name", "") or getattr(info, "printer_name", ""),
        "manufacturer": getattr(info, "manufacturer", ""),
        "model": getattr(info, "model", ""),
        "serial": getattr(info, "serial", ""),
        "firmware": getattr(info, "version", ""),
        "uptime": getattr(info, "uptime", None),
        "location": getattr(info, "location", ""),
        "command_set": getattr(info, "command_set", ""),
        "state": getattr(state, "printer_state", ""),
        "state_msg": getattr(state, "message", ""),
        "reasons": getattr(state, "reasons", ""),
        "path": used_path,
        "tls": used_tls,
        "markers": [],
    }
    for m in markers:
        out["markers"].append({
            "name": getattr(m, "name", ""),
            "color": getattr(m, "color", ""),
            "level": getattr(m, "level", None),
            "high": getattr(m, "high_level", 100),
            "type": getattr(m, "marker_type", ""),
        })
    return out


def _ep_snmp_clean(val):
    if val is None:
        return None
    s = str(val)
    low = s.lower()
    if ("no such object" in low or "no such instance" in low
            or "nosuchobject" in low or "nosuchinstance" in low
            or "endofmibview" in low or s.strip() == ""):
        return None
    return s


async def _a_ep_snmp_get(ip, community, oids, timeout, retries):
    names = list(oids.keys())
    tgt = await _Udp.create((ip, 161), timeout=timeout, retries=retries)
    objs = [_OT(_OID(oids[n])) for n in names]
    ei, es, ex, vbs = await _snmp_get_cmd(
        _Eng(), _Comm(community, mpModel=1), tgt, _Ctx(), *objs)
    if ei:
        return {"__error__": str(ei)}
    if es:
        return {"__error__": es.prettyPrint()}
    out = {}
    for name, vb in zip(names, vbs):
        try:
            cv = _ep_snmp_clean(vb[1].prettyPrint())
            if cv is not None:
                out[name] = cv
        except Exception:
            pass
    return out


def ep_snmp_get(ip, community, oids, timeout=2, retries=1):
    if not EP_HAVE_SNMP:
        return {"__error__": "pysnmp nicht installiert"}
    try:
        if EP_SNMP_MODE == "async7":
            return ep_run_async(_a_ep_snmp_get(ip, community, oids, timeout, retries))
        names = list(oids.keys())
        objs = [_OT(_OID(oids[n])) for n in names]
        it = _snmp_get_cmd(_Eng(), _Comm(community, mpModel=1),
                           _Udp((ip, 161), timeout=timeout, retries=retries),
                           _Ctx(), *objs)
        ei, es, ex, vbs = next(it)
        if ei:
            return {"__error__": str(ei)}
        if es:
            return {"__error__": es.prettyPrint()}
        out = {}
        for name, vb in zip(names, vbs):
            try:
                cv = _ep_snmp_clean(vb[1].prettyPrint())
                if cv is not None:
                    out[name] = cv
            except Exception:
                pass
        return out
    except Exception as e:
        return {"__error__": str(e)}


async def _a_ep_snmp_walk(ip, community, base_oid, timeout, retries, max_rows):
    rows = []
    tgt = await _Udp.create((ip, 161), timeout=timeout, retries=retries)
    async for (ei, es, ex, vbs) in _snmp_walk_cmd(
            _Eng(), _Comm(community, mpModel=1), tgt, _Ctx(),
            _OT(_OID(base_oid)), lexicographicMode=False):
        if ei or es:
            break
        for vb in vbs:
            rows.append((str(vb[0]), vb[1].prettyPrint()))
        if len(rows) >= max_rows:
            break
    return rows


def ep_snmp_walk(ip, community, base_oid, timeout=2, retries=1, max_rows=64):
    if not EP_HAVE_SNMP:
        return []
    try:
        if EP_SNMP_MODE == "async7":
            return ep_run_async(_a_ep_snmp_walk(ip, community, base_oid,
                                                timeout, retries, max_rows))
        rows = []
        it = _snmp_walk_cmd(_Eng(), _Comm(community, mpModel=1),
                            _Udp((ip, 161), timeout=timeout, retries=retries),
                            _Ctx(), _OT(_OID(base_oid)),
                            lexicographicMode=False)
        for (ei, es, ex, vbs) in it:
            if ei or es:
                break
            for vb in vbs:
                rows.append((str(vb[0]), vb[1].prettyPrint()))
            if len(rows) >= max_rows:
                break
        return rows
    except Exception:
        return []


def ep_snmp_ink(ip, community, timeout=2):
    desc = ep_snmp_walk(ip, community, EP_OID_WALK["supDesc"], timeout=timeout)
    lvl = ep_snmp_walk(ip, community, EP_OID_WALK["supLvl"], timeout=timeout)
    mx = ep_snmp_walk(ip, community, EP_OID_WALK["supMax"], timeout=timeout)
    d = [v for _, v in desc]
    lv = [v for _, v in lvl]
    mv = [v for _, v in mx]
    out = []
    for i in range(max(len(d), len(lv))):
        name = d[i] if i < len(d) else "Supply %d" % (i + 1)
        try:
            cur = int(lv[i]) if i < len(lv) else -1
        except Exception:
            cur = -1
        try:
            mxi = int(mv[i]) if i < len(mv) else 100
        except Exception:
            mxi = 100
        pct = None
        if cur >= 0 and mxi > 0:
            pct = max(0, min(100, round(cur * 100.0 / mxi)))
        out.append({"name": name, "cur": cur, "max": mxi, "pct": pct})
    return out


class PrinterModule(tk.Frame):
    """Layer: Epson WF-7830 (Sidebar-GUI). Eigene Config in %APPDATA%."""

    def __init__(self, parent):
        super().__init__(parent)
        from tkinter import filedialog, messagebox

        PRIMARY = THEME["card"]
        SIDEBAR = THEME["panel"]
        SIDEBAR_ACT = "#2C2C2E"
        ACCENT = THEME["acc2"]
        BG = THEME["bg"]
        CARD = THEME["card"]
        TEXT = THEME["ink"]
        MUTED = THEME["mut"]
        OK = THEME["ok"]
        WARN = THEME["warn"]
        BORDER = THEME["line"]
        FONT = "Segoe UI" if os.name == "nt" else "DejaVu Sans"

        cfg = ep_load_config()
        root = self                      # Alias - haelt die Original-Closures gueltig
        self.configure(bg=BG)

        ui_q = queue.Queue()

        def ui(fn):
            ui_q.put(fn)

        def submit(fn):
            threading.Thread(target=fn, daemon=True).start()

        def poll():
            try:
                while True:
                    fn = ui_q.get_nowait()
                    try:
                        fn()
                    except Exception:
                        pass
            except queue.Empty:
                pass
            root.after(80, poll)

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("EP.Accent.TButton", background=ACCENT, foreground="#FFFFFF",
                        font=(FONT, 10, "bold"), borderwidth=0, padding=(14, 8))
        style.map("EP.Accent.TButton", background=[("active", "#3B78E0")])
        style.configure("EP.Ghost.TButton", background=CARD, foreground=TEXT,
                        font=(FONT, 10), borderwidth=1, relief="solid", padding=(12, 7))
        style.map("EP.Ghost.TButton", background=[("active", THEME["panel2"])])
        style.configure("EP.Treeview", rowheight=24, fieldbackground=CARD,
                        background=CARD, foreground=TEXT, borderwidth=0)
        style.configure("EP.Treeview.Heading", background=THEME["panel2"],
                        foreground=TEXT)

        state = {"connected": False, "ip": ep_host(cfg["ip"]) or EP_DEFAULT_IP}
        _tmp_files = []                  # Auto-Login-Dateien (Passwort) - beim Beenden loeschen
        frames = {}
        nav_btns = {}
        widgets = {}

        header = tk.Frame(root, bg=PRIMARY, height=50)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)
        # v1.7.9: zweite Kopfzeile (IP + Verbinden), damit alles auf den Schirm passt
        header2 = tk.Frame(root, bg=PRIMARY)
        header2.pack(side="top", fill="x")
        tk.Label(header, text="Epson WF-7830", bg=PRIMARY, fg="#FFFFFF",
                 font=(FONT, 15, "bold")).pack(side="left", padx=(18, 6))
        tk.Label(header, text="Netzwerk-Control", bg=PRIMARY, fg="#C7D0DE",
                 font=(FONT, 11)).pack(side="left")
        pill = tk.Label(header, text="  nicht verbunden  ", bg="#5A2E33",
                        fg="#FFD7D7", font=(FONT, 9, "bold"), padx=6, pady=3)
        pill.pack(side="right", padx=(6, 18))
        widgets["pill"] = pill
        admin_pill = tk.Label(header, text="  Admin: -  ", bg="#3A4350",
                              fg="#C7D0DE", font=(FONT, 9, "bold"), padx=6, pady=3)
        admin_pill.pack(side="right", padx=(6, 0))
        admin = {"ok": False, "session": None, "action": "", "fields": {}, "method": "post",
                 "login_page": "", "busy": False}

        def set_admin_pill(ok, msg):
            admin["ok"] = ok
            if ok:
                admin_pill.configure(text="  Admin angemeldet  ", bg="#234A33", fg="#B9F2CE")
            elif msg == "busy":
                admin_pill.configure(text="  Admin: Anmeldung ...  ", bg="#4A4430", fg="#FFE6B3")
            else:
                admin_pill.configure(text="  Admin: nicht angemeldet  ", bg="#5A2E33", fg="#FFD7D7")

        def _rm_tmp(path):
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception:
                pass
            if path in _tmp_files:
                _tmp_files.remove(path)

        def admin_login(after=None):
            if admin["busy"]:
                # v1.9.3: laufende Anmeldung - Rueckruf vormerken statt verwerfen
                if after:
                    admin.setdefault("waiters", []).append(after)
                return
            pw = cfg.get("admin_password", "")
            if not pw:
                set_admin_pill(False, "")
                log("Admin: kein Admin-Passwort gespeichert (Reiter Einstellungen).")
                if after:
                    after(False)
                return
            admin["busy"] = True
            set_admin_pill(False, "busy")
            ip_at_start = state["ip"]
            base = "%s://%s" % (ep_scheme(cfg), ip_at_start)
            user = cfg.get("admin_user", "")
            tmo = cfg.get("timeout", 3) + 3

            def work():
                res = ep_wc_login(base, pw, user, timeout=tmo)
                if not res["ok"] and ep_scheme(cfg) == "http":
                    res2 = ep_wc_login("https://%s" % ip_at_start, pw, user, timeout=tmo)
                    if res2["ok"] or res2.get("action"):
                        res = res2

                def apply():
                    admin["busy"] = False
                    waiters = ([after] if after else []) + admin.pop("waiters", [])
                    if state["ip"] != ip_at_start:
                        # IP inzwischen geaendert -> Ergebnis gilt nicht fuer den neuen Drucker
                        admin["session"] = None
                        set_admin_pill(False, "")
                        log("Admin-Anmeldung verworfen (IP wurde inzwischen geaendert).")
                        ok = False
                    else:
                        for k in ("session", "action", "fields", "method", "login_page"):
                            admin[k] = res.get(k)
                        set_admin_pill(res["ok"], res["msg"])
                        log("Admin-Anmeldung: %s" % res["msg"])
                        ok = res["ok"]
                    for cb in waiters:
                        try:
                            cb(ok)
                        except Exception as exc:
                            log("Admin-Rueckruf-Fehler: %s" % exc)
                ui(apply)
            submit(work)
        ip_var = tk.StringVar(value=state["ip"])
        ipbox = tk.Frame(header2, bg=PRIMARY)
        ipbox.pack(side="left", padx=(18, 6), pady=(0, 8))
        tk.Label(ipbox, text="IP", bg=PRIMARY, fg="#C7D0DE",
                 font=(FONT, 9)).pack(side="left", padx=(0, 4))
        ip_entry = tk.Entry(ipbox, textvariable=ip_var, width=15, relief="flat",
                            font=(FONT, 10), bg="#2C2C2E", fg="#FFFFFF",
                            insertbackground="#FFFFFF")
        ip_entry.pack(side="left", ipady=4)

        conn_btn = tk.Button(header2, text="Verbinden / Aktualisieren", relief="flat",
                             bg=ACCENT, fg="#FFFFFF", font=(FONT, 10, "bold"),
                             activebackground="#3B78E0", activeforeground="#FFFFFF",
                             cursor="hand2", padx=12, pady=6,
                             command=lambda: refresh_all())
        conn_btn.pack(side="left", padx=6, pady=(0, 8))

        body = tk.Frame(root, bg=BG)
        body.pack(side="top", fill="both", expand=True)
        sidebar = tk.Frame(body, bg=SIDEBAR, width=190)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        content = tk.Frame(body, bg=BG)
        content.pack(side="left", fill="both", expand=True)

        NAV = [
            ("uebersicht", "  Uebersicht"),
            ("tinte", "  Tinte & Verbrauch"),
            ("netzwerk", "  Netzwerk"),
            ("drucken", "  Drucken / Kommandos"),
            ("druckeinst", "  Druck-Einstellungen"),
            ("scannen", "  Scan-Einstellungen"),
            ("wartung", "  Wartung / Bedienfeld"),
            ("webconfig", "  Web Config"),
            ("diagnose", "  Diagnose"),
            ("settings", "  Einstellungen"),
        ]

        def show(name):
            for n, fr in frames.items():
                fr.pack_forget()
            frames[name].pack(fill="both", expand=True)
            for n, b in nav_btns.items():
                if n == name:
                    b.configure(bg=SIDEBAR_ACT, fg="#FFFFFF")
                else:
                    b.configure(bg=SIDEBAR, fg="#AEB8C7")

        tk.Frame(sidebar, bg=SIDEBAR, height=10).pack()
        for name, label in NAV:
            b = tk.Button(sidebar, text=label, anchor="w", relief="flat",
                          bg=SIDEBAR, fg="#AEB8C7", font=(FONT, 10, "bold"),
                          activebackground=SIDEBAR_ACT, activeforeground="#FFFFFF",
                          bd=0, padx=16, pady=11, cursor="hand2",
                          command=lambda n=name: show(n))
            b.pack(fill="x")
            nav_btns[name] = b
        tk.Frame(sidebar, bg=SIDEBAR).pack(fill="both", expand=True)
        tk.Label(sidebar, text="T. Pfeiffer  |  v%s" % EP_VERSION, bg=SIDEBAR,
                 fg="#6D7A90", font=(FONT, 8)).pack(side="bottom", pady=8)

        def make_scroll(parent):
            canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
            vsb = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
            inner = tk.Frame(canvas, bg=BG)
            hsb = ttk.Scrollbar(parent, orient="horizontal", command=canvas.xview)
            win = canvas.create_window((0, 0), window=inner, anchor="nw")

            def _sync(_e=None):
                # v1.7.9: Breite = max(Sichtbreite, Inhaltsbreite) -> nichts wird
                # abgeschnitten; waagerechte Leiste nur bei Bedarf
                try:
                    cw = canvas.winfo_width()
                    rw = inner.winfo_reqwidth()
                    canvas.itemconfig(win, width=max(cw, rw))
                    canvas.configure(scrollregion=canvas.bbox("all"))
                    if rw > cw + 2 and cw > 1:
                        if not hsb.winfo_ismapped():
                            hsb.pack(side="bottom", fill="x", before=canvas)
                    elif hsb.winfo_ismapped():
                        hsb.pack_forget()
                except Exception:
                    pass
            inner.bind("<Configure>", _sync)
            canvas.bind("<Configure>", _sync)
            canvas.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
            vsb.pack(side="right", fill="y")
            canvas.pack(side="left", fill="both", expand=True)
            return inner

        def card(parent, title=None):
            outer = tk.Frame(parent, bg=BORDER)
            outer.pack(fill="x", padx=18, pady=8)
            inner = tk.Frame(outer, bg=CARD)
            inner.pack(fill="both", expand=True, padx=1, pady=1)
            if title:
                tk.Label(inner, text=title, bg=CARD, fg=THEME["acc"],
                         font=(FONT, 11, "bold")).pack(anchor="w", padx=14, pady=(10, 2))
                tk.Frame(inner, bg=BORDER, height=1).pack(fill="x", padx=14, pady=(0, 6))
            return inner

        def kv_row(parent, key, value_var):
            r = tk.Frame(parent, bg=CARD)
            r.pack(fill="x", padx=14, pady=2)
            tk.Label(r, text=key, bg=CARD, fg=MUTED, font=(FONT, 10),
                     width=20, anchor="w").pack(side="left")
            tk.Label(r, textvariable=value_var, bg=CARD, fg=TEXT,
                     font=(FONT, 10, "bold"), anchor="w",
                     justify="left", wraplength=560).pack(side="left", fill="x", expand=True)

        class InkBar(tk.Frame):
            def __init__(self, parent):
                super().__init__(parent, bg=CARD)
                self.lbl = tk.Label(self, bg=CARD, fg=TEXT, font=(FONT, 10, "bold"),
                                    width=22, anchor="w")
                self.lbl.pack(side="left", padx=(14, 6))
                self.cv = tk.Canvas(self, height=18, bg=CARD, highlightthickness=0)
                self.cv.pack(side="left", fill="x", expand=True, padx=(0, 8))
                self.pctl = tk.Label(self, bg=CARD, fg=MUTED, font=(FONT, 9),
                                     width=6, anchor="e")
                self.pctl.pack(side="left", padx=(0, 14))
                self.cv.bind("<Configure>", lambda e: self._draw())
                self._pct = None
                self._col = "#6B7685"

            def set(self, name, pct, color):
                self.lbl.configure(text=name)
                self._pct = pct
                self._col = color
                self.pctl.configure(text=("%d%%" % pct) if pct is not None else "n/a")
                self._draw()

            def _draw(self):
                self.cv.delete("all")
                w = self.cv.winfo_width() or 300
                h = 18
                self.cv.create_rectangle(0, 4, w, h - 2, fill="#2C2C2E", outline="", width=0)
                if self._pct is not None:
                    fw = int((w) * self._pct / 100.0)
                    self.cv.create_rectangle(0, 4, fw, h - 2, fill=self._col, outline="", width=0)

        # LAYER 1 - UEBERSICHT
        f = tk.Frame(content, bg=BG); frames["uebersicht"] = f
        ov = make_scroll(f)
        dash = card(ov, "Geraet")
        v = {}
        for key, label in [("name", "Name"), ("model", "Modell"),
                           ("serial", "Seriennummer"), ("firmware", "Firmware"),
                           ("state", "Status"), ("uptime", "Laufzeit"),
                           ("pages", "Seitenzaehler (Life)")]:
            v[key] = tk.StringVar(value="-")
            kv_row(dash, label, v[key])
        tk.Frame(dash, bg=CARD, height=8).pack()
        widgets["ov"] = v
        reach = card(ov, "Erreichbarkeit")
        reach_holder = tk.Frame(reach, bg=CARD)
        reach_holder.pack(fill="x", padx=14, pady=(0, 10))
        widgets["reach_holder"] = reach_holder
        ink_ov = card(ov, "Tinte (Schnellansicht)")
        ink_ov_holder = tk.Frame(ink_ov, bg=CARD)
        ink_ov_holder.pack(fill="x", pady=(0, 10))
        widgets["ink_ov_holder"] = ink_ov_holder

        # LAYER 2 - TINTE
        f = tk.Frame(content, bg=BG); frames["tinte"] = f
        tv = make_scroll(f)
        inkc = card(tv, "Tinten- & Verbrauchsstaende")
        ink_holder = tk.Frame(inkc, bg=CARD)
        ink_holder.pack(fill="x", pady=(0, 12))
        widgets["ink_holder"] = ink_holder
        tk.Label(inkc, text="Quelle: IPP (bevorzugt) bzw. SNMP Printer-MIB. "
                 "Anzeige inkl. Wartungstank, sofern gemeldet.",
                 bg=CARD, fg=MUTED, font=(FONT, 8), justify="left",
                 wraplength=680).pack(anchor="w", padx=14, pady=(0, 10))

        # LAYER 3 - NETZWERK
        f = tk.Frame(content, bg=BG); frames["netzwerk"] = f
        nv = make_scroll(f)
        netcard = card(nv, "Netzwerk-Info")
        nvv = {}
        for key, label in [("ip", "IP-Adresse"), ("sysname", "Hostname"),
                           ("descr", "System-Beschreibung")]:
            nvv[key] = tk.StringVar(value="-")
            kv_row(netcard, label, nvv[key])
        tk.Frame(netcard, bg=CARD, height=8).pack()
        widgets["net"] = nvv
        portcard = card(nv, "Port-Scan")
        port_holder = tk.Frame(portcard, bg=CARD)
        port_holder.pack(fill="x", padx=14, pady=(0, 10))
        widgets["port_holder"] = port_holder

        # LAYER 4 - DRUCKEN / KOMMANDOS
        f = tk.Frame(content, bg=BG); frames["drucken"] = f
        dv = make_scroll(f)
        filecard = card(dv, "Datei roh an Port 9100 senden")
        tk.Label(filecard, text="Sendet eine Datei 1:1 an den RAW-Port (z.B. PRN / "
                 "ESC-P-R / PCL-Job). Verbraucht Papier/Tinte.",
                 bg=CARD, fg=MUTED, font=(FONT, 9), justify="left",
                 wraplength=680).pack(anchor="w", padx=14)
        frow = tk.Frame(filecard, bg=CARD)
        frow.pack(fill="x", padx=14, pady=10)
        file_var = tk.StringVar(value="")
        tk.Entry(frow, textvariable=file_var, relief="flat", bg="#2C2C2E",
                 font=(FONT, 10)).pack(side="left", fill="x", expand=True, ipady=4)

        def pick_file():
            p = filedialog.askopenfilename(title="Datei waehlen")
            if p:
                file_var.set(p)
        ttk.Button(frow, text="...", style="EP.Ghost.TButton",
                   command=pick_file).pack(side="left", padx=6)

        def send_file():
            p = file_var.get().strip()
            if not p or not os.path.isfile(p):
                messagebox.showwarning("Datei", "Bitte eine gueltige Datei waehlen.")
                return
            if not messagebox.askyesno("Senden bestaetigen",
                                       "Datei jetzt an %s:9100 senden?\n%s"
                                       % (state["ip"], os.path.basename(p))):
                return

            def work():
                try:
                    with open(p, "rb") as fh:
                        data = fh.read()
                except Exception as e:
                    ui(lambda e=e: log("Datei-Fehler: %s" % e))
                    return
                ok, msg = ep_raw_send(state["ip"], data)
                ui(lambda: log(("OK  " if ok else "FEHLER  ") + msg))
            submit(work)
        ttk.Button(filecard, text="Datei senden", style="EP.Accent.TButton",
                   command=send_file).pack(anchor="e", padx=14, pady=(0, 12))

        textcard = card(dv, "Text-Testdruck (ESC/P-R)")
        txt = tk.Text(textcard, height=4, font=(FONT, 10), bg="#2C2C2E",
                      relief="flat", wrap="word")
        txt.pack(fill="x", padx=14, pady=8)
        txt.insert("1.0", "Pfeiffer-Audio -- WF-7830 Testdruck\n")

        def send_text():
            content_txt = txt.get("1.0", "end").rstrip("\n")
            if not content_txt:
                return
            if not messagebox.askyesno("Testdruck", "Text jetzt drucken (Port 9100)?"):
                return
            payload = b"\x1b@" + content_txt.encode("latin-1", "replace") + b"\r\n\x0c"

            def work():
                ok, msg = ep_raw_send(state["ip"], payload)
                ui(lambda: log(("OK  " if ok else "FEHLER  ") + msg))
            submit(work)
        ttk.Button(textcard, text="Testdruck senden", style="EP.Accent.TButton",
                   command=send_text).pack(anchor="e", padx=14, pady=(0, 12))

        hexcard = card(dv, "Roh-Kommando (Hex) senden")
        tk.Label(hexcard, text="Beliebige Bytes an einen Port senden - fuer eigene "
                 "Protokoll-Experimente. Format: 1B 40 0C  (oder 0x1B,0x40).",
                 bg=CARD, fg=MUTED, font=(FONT, 9), justify="left",
                 wraplength=680).pack(anchor="w", padx=14)
        hrow = tk.Frame(hexcard, bg=CARD)
        hrow.pack(fill="x", padx=14, pady=8)
        hex_var = tk.StringVar(value="1B 40 0C")
        tk.Entry(hrow, textvariable=hex_var, relief="flat", bg="#2C2C2E",
                 font=("Consolas" if os.name == "nt" else "monospace", 10)
                 ).pack(side="left", fill="x", expand=True, ipady=4)
        tk.Label(hrow, text="Port", bg=CARD, fg=MUTED,
                 font=(FONT, 9)).pack(side="left", padx=(8, 4))
        hexport_var = tk.StringVar(value="9100")
        tk.Entry(hrow, textvariable=hexport_var, width=6, relief="flat",
                 bg="#2C2C2E", font=(FONT, 10)).pack(side="left", ipady=4)

        def send_hex():
            try:
                data = ep_parse_hex(hex_var.get())
                port = int(hexport_var.get())
            except Exception as e:
                messagebox.showwarning("Hex", "Eingabe ungueltig: %s" % e)
                return
            if not messagebox.askyesno("Senden", "%d Bytes an %s:%d senden?"
                                       % (len(data), state["ip"], port)):
                return

            def work():
                ok, msg = ep_raw_send(state["ip"], data, port=port)
                ui(lambda: log(("OK  " if ok else "FEHLER  ") + msg))
            submit(work)
        ttk.Button(hexcard, text="Hex senden", style="EP.Accent.TButton",
                   command=send_hex).pack(anchor="e", padx=14, pady=(0, 12))

        # LAYER 4b - WARTUNG / BEDIENFELD (v1.7.1)
        #  Funktionen, die sonst am Touchpanel des Druckers ausgeloest werden.
        # LAYER - SCANNEN / SCAN-EINSTELLUNGEN  (v1.18.1)
        f = tk.Frame(content, bg=BG); frames["scannen"] = f
        scv = make_scroll(f)
        scan_o = dict(ESCL_DEFAULT_OPTS)
        scan_o.update(cfg.get("scan_opts") or {})
        scan_o["adjust"] = dict(scan_o.get("adjust") or {})
        scan_st = {"caps": escl_norm_caps(cfg.get("scan_caps")) or ESCL_FALLBACK, "base": None,
                   "busy": False, "stop": False, "files": []}

        def s_note(parent, text, color=None):
            tk.Label(parent, text=text, bg=CARD, fg=color or MUTED, font=(FONT, 9),
                     justify="left", wraplength=540).pack(anchor="w", padx=14, pady=(0, 4))

        sinfo = card(scv, "Scanner (eSCL / AirScan) - was das Geraet kann")
        s_note(sinfo, "Liest die Faehigkeiten direkt aus dem Drucker (Quellen, Farbmodi, "
               "Aufloesungen, Dateiformate, Scanflaeche, Bildregler). Daraus werden unten "
               "alle Scan-Einstellungen gebaut - es wird nur angeboten, was das Geraet kann.")
        sv_info = {}
        for key, label in [("model", "Modell"), ("version", "eSCL-Version"),
                           ("serial", "Seriennummer"), ("sources", "Quellen"),
                           ("area", "Max. Scanflaeche"), ("optical", "Optische Aufloesung"),
                           ("adf", "Einzug (ADF)"), ("adjust", "Bildregler"),
                           ("state", "Scannerstatus")]:
            sv_info[key] = tk.StringVar(value="-")
            kv_row(sinfo, label, sv_info[key])
        scan_msg = tk.StringVar(value="")
        tk.Label(sinfo, textvariable=scan_msg, bg=CARD, fg=THEME["acc"],
                 font=(FONT, 9, "bold"), justify="left", wraplength=540
                 ).pack(anchor="w", padx=14, pady=(4, 0))
        srow = tk.Frame(sinfo, bg=CARD)
        srow.pack(fill="x", padx=14, pady=(6, 12))

        def show_caps():
            c = scan_st["caps"]
            sv_info["model"].set(c.get("model") or ("-  (Standardwerte, noch nicht geladen)"
                                                    if c.get("fallback") else "-"))
            sv_info["version"].set(c.get("version") or "-")
            sv_info["serial"].set(c.get("serial") or "-")
            sv_info["sources"].set(", ".join(ESCL_SRC_TXT.get(k, k) for k in c["sources"]) or "-")
            pl = c["sources"].get("Platen") or next(iter(c["sources"].values()), None)
            if pl:
                sv_info["area"].set("%.0f x %.0f mm (Vorlagenglas)" % (
                    pl["max_w"] / ESCL_PER_MM, pl["max_h"] / ESCL_PER_MM))
                sv_info["optical"].set(pl.get("optical") or "-")
            a = c.get("adf") or {}
            sv_info["adf"].set(("Kapazitaet %s Blatt" % a["capacity"] if a.get("capacity") else
                                "vorhanden" if a else "-") +
                               (", beidseitig" if "FeederDuplex" in c["sources"] else ""))
            names = dict(ESCL_ADJ)
            sv_info["adjust"].set(", ".join(names.get(k, k) for k in c.get("adjust", {})) or
                                  "keine (Geraet meldet keine Regler)")

        def scan_load_caps(after=None):
            ip = state["ip"]
            scan_msg.set("Lese Scanner-Faehigkeiten von %s ..." % ip)

            def work():
                try:
                    cl = EsclClient(ip, timeout=cfg.get("timeout", 3) + 3)
                    caps = cl.caps()
                    err, base = None, cl.base
                except Exception as e:
                    caps, err, base = None, str(e), None

                def apply():
                    if caps:
                        scan_st["caps"], scan_st["base"] = caps, base
                        cfg["scan_caps"] = caps
                        ep_save_config(cfg)
                        show_caps()
                        scan_render()
                        scan_msg.set("Faehigkeiten geladen (%s) - %d Quellen." % (
                            base, len(caps["sources"])))
                        log("Scanner: Faehigkeiten geladen von %s" % base)
                    else:
                        scan_msg.set("Scanner nicht erreichbar: %s" % err)
                        log("Scanner: %s" % err)
                    if after:
                        after(bool(caps))
                ui(apply)
            submit(work)

        def scan_read_status():
            ip = state["ip"]

            def work():
                try:
                    st = EsclClient(ip, timeout=cfg.get("timeout", 3) + 3,
                                    base=scan_st["base"]).status()
                    txt = ESCL_STATE_TXT.get(st["state"], st["state"] or "-")
                    if st["adf"]:
                        txt += ", Einzug: %s" % ESCL_STATE_TXT.get(st["adf"], st["adf"])
                    if st["jobs"]:
                        txt += ", %d Auftraege im Speicher" % len(st["jobs"])
                except Exception as e:
                    txt = "nicht lesbar: %s" % e
                ui(lambda: sv_info["state"].set(txt))
            submit(work)

        ttk.Button(srow, text="Faehigkeiten laden", style="EP.Accent.TButton",
                   command=scan_load_caps).pack(side="left")
        ttk.Button(srow, text="Scannerstatus lesen", style="EP.Ghost.TButton",
                   command=scan_read_status).pack(side="left", padx=6)

        # ---- Scan-Einstellungen (alle Faehigkeiten) ----
        sset = card(scv, "Scan-Einstellungen")
        s_note(sset, "Alle Werte werden gespeichert und bei jedem Scan verwendet. Felder, die "
               "das Geraet nicht kann, erscheinen nicht. Bildregler: Mitte = Normalwert des "
               "Geraets.")
        sbox = tk.Frame(sset, bg=CARD)
        sbox.pack(fill="x", padx=14, pady=4)
        scan_ui = {"adj": {}}

        def s_row(label):
            r = tk.Frame(sbox, bg=CARD)
            r.pack(fill="x", pady=2)
            tk.Label(r, text=label, bg=CARD, fg=TEXT, font=(FONT, 10), width=22,
                     anchor="w").pack(side="left")
            return r

        def s_combo(label, key, pairs, width=26, on_change=None):
            """pairs: [(wert, anzeige)] - speichert den Wert, zeigt die Anzeige."""
            r = s_row(label)
            txts = [t for _v, t in pairs]
            cur = next((t for v, t in pairs if v == scan_o.get(key)), txts[0] if txts else "")
            if pairs and scan_o.get(key) not in [v for v, _t in pairs]:
                scan_o[key] = pairs[0][0]
            var = tk.StringVar(value=cur)
            cb = ttk.Combobox(r, textvariable=var, state="readonly", width=width, values=txts)
            cb.pack(side="left")

            def chg(_e=None):
                scan_o[key] = next((v for v, t in pairs if t == var.get()), scan_o.get(key))
                if on_change:
                    on_change()
            cb.bind("<<ComboboxSelected>>", chg)
            return r

        def s_entry(parent, key, width=8):
            var = tk.StringVar(value=str(scan_o.get(key, "")))
            e = tk.Entry(parent, textvariable=var, width=width, relief="flat", bg="#2C2C2E",
                         fg=TEXT, insertbackground=TEXT, font=(FONT, 10))
            e.pack(side="left", ipady=3, padx=(0, 6))
            var.trace_add("write", lambda *_a: scan_o.__setitem__(key, var.get().strip()))
            return var

        def s_check(parent, text, key):
            var = tk.BooleanVar(value=bool(scan_o.get(key)))
            tk.Checkbutton(parent, text=text, variable=var, bg=CARD, fg=TEXT, selectcolor="#2C2C2E",
                           activebackground=CARD, activeforeground=TEXT, font=(FONT, 10),
                           command=lambda: scan_o.__setitem__(key, bool(var.get()))
                           ).pack(side="left", padx=(0, 12))
            return var

        def scan_render():
            for w in sbox.winfo_children():
                w.destroy()
            scan_ui["adj"] = {}
            c = scan_st["caps"]
            srcs = list(c["sources"]) or ["Platen"]
            if scan_o.get("source") not in srcs:
                scan_o["source"] = srcs[0]
            s_combo("Quelle", "source", [(k, ESCL_SRC_TXT.get(k, k)) for k in srcs],
                    on_change=scan_render)
            sc = c["sources"].get(scan_o["source"]) or _ESCL_FALLBACK_SRC
            if sc.get("intents"):
                s_combo("Art der Vorlage", "intent",
                        [(k, ESCL_INTENT_TXT.get(k, k)) for k in sc["intents"]])
            s_combo("Farbmodus", "color", [(k, ESCL_COLOR_TXT.get(k, k)) for k in sc["colors"]],
                    on_change=scan_render)
            res_pairs = [("%dx%d" % r, escl_res_text(r)) for r in sc["res"]]
            if scan_o.get("res") and "x" not in str(scan_o["res"]):
                scan_o["res"] = "%sx%s" % (scan_o["res"], scan_o["res"])
            s_combo("Aufloesung", "res", res_pairs)
            s_combo("Dateiformat", "format", [(k, "%s  (%s)" % (ESCL_FMT_TXT.get(k, k), k))
                                              for k in sc["formats"]])
            s_combo("Papier- / Scangroesse", "paper", [(p[0], p[0]) for p in ESCL_PAPER],
                    on_change=scan_render)
            if scan_o.get("paper") == ESCL_PAPER[-1][0]:
                r = s_row("Eigene Groesse (mm)")
                tk.Label(r, text="Breite", bg=CARD, fg=MUTED, font=(FONT, 9)).pack(side="left")
                s_entry(r, "custom_w", 6)
                tk.Label(r, text="Hoehe", bg=CARD, fg=MUTED, font=(FONT, 9)).pack(side="left")
                s_entry(r, "custom_h", 6)
            r = s_row("Versatz links / oben (mm)")
            s_entry(r, "off_x", 6)
            s_entry(r, "off_y", 6)
            tk.Label(r, text="max. %.0f x %.0f mm" % (sc["max_w"] / ESCL_PER_MM,
                                                     sc["max_h"] / ESCL_PER_MM),
                     bg=CARD, fg=MUTED, font=(FONT, 9)).pack(side="left")
            if sc.get("color_spaces"):
                s_combo("Farbraum", "color_space", [(k, k) for k in sc["color_spaces"]])
            if sc.get("binary") and scan_o.get("color") == "BlackAndWhite1":
                s_combo("Schwarzweiss-Wiedergabe", "binary",
                        [(k, {"Halftone": "Raster (Halbton)", "Threshold": "Schwellwert"}.get(k, k))
                         for k in sc["binary"]])
            names = dict(ESCL_ADJ)
            for name, _lbl in ESCL_ADJ:
                a = c.get("adjust", {}).get(name)
                if not a or (name == "Threshold" and scan_o.get("color") != "BlackAndWhite1"):
                    continue
                r = s_row(names[name])
                val = _escl_int(scan_o["adjust"].get(name), a["normal"])
                var = tk.IntVar(value=max(a["min"], min(a["max"], val)))
                tk.Scale(r, from_=a["min"], to=a["max"], resolution=a["step"], orient="horizontal",
                         variable=var, length=200, bg=CARD, fg=TEXT, troughcolor="#2C2C2E",
                         highlightthickness=0, showvalue=True, font=(FONT, 8),
                         command=lambda _v, n=name, vv=var: scan_o["adjust"].__setitem__(n, vv.get())
                         ).pack(side="left")
                tk.Label(r, text="Normal %d (%d..%d)" % (a["normal"], a["min"], a["max"]),
                         bg=CARD, fg=MUTED, font=(FONT, 8)).pack(side="left", padx=6)
                scan_ui["adj"][name] = (var, a["normal"])
            if c.get("blank") or c.get("blank_remove"):
                r = s_row("Leerseiten")
                if c.get("blank"):
                    s_check(r, "erkennen", "blank")
                if c.get("blank_remove"):
                    s_check(r, "erkennen und entfernen", "blank_remove")
            r = s_row("Ablage")
            fvar = s_entry(r, "folder", 34)
            if not fvar.get():
                fvar.set(escl_scan_dir())

            def pick_dir():
                d = filedialog.askdirectory(initialdir=fvar.get() or escl_scan_dir())
                if d:
                    fvar.set(d)
            ttk.Button(r, text="...", style="EP.Ghost.TButton", command=pick_dir).pack(side="left")
            r = s_row("Dateiname beginnt mit")
            s_entry(r, "prefix", 20)
            tk.Label(r, text="+ Datum_Uhrzeit", bg=CARD, fg=MUTED, font=(FONT, 9)).pack(side="left")
            r = s_row("Nach dem Scan")
            s_check(r, "mehrere Seiten zu einer PDF", "merge_pdf")
            s_check(r, "Datei oeffnen", "open_after")
            if c.get("fallback"):
                s_note(sbox, "Standardwerte - 'Faehigkeiten laden' holt die echten Werte des "
                       "Geraets.", WARN)

        def scan_defaults():
            c = scan_st["caps"]
            keep = {k: scan_o.get(k) for k in ("folder", "prefix", "open_after", "merge_pdf")}
            scan_o.clear()
            scan_o.update(ESCL_DEFAULT_OPTS)
            scan_o.update(keep)
            scan_o["adjust"] = {k: a["normal"] for k, a in c.get("adjust", {}).items()}
            scan_render()
            scan_msg.set("Standardwerte gesetzt - 'Speichern' merkt sie sich.")

        def scan_save(quiet=False):
            cfg["scan_opts"] = dict(scan_o)
            ok = ep_save_config(cfg)
            if not quiet:
                scan_msg.set("Scan-Einstellungen gespeichert." if ok else "Speichern fehlgeschlagen!")
            return ok

        def scan_open(path):
            try:
                if os.name == "nt":
                    os.startfile(path)  # noqa
                else:
                    webbrowser.open("file://" + path)
            except Exception as e:
                log("Oeffnen fehlgeschlagen: %s" % e)

        def scan_start():
            if scan_st["busy"]:
                return
            scan_save(quiet=True)
            if scan_st["caps"].get("fallback"):
                scan_load_caps(after=lambda ok: scan_start() if ok else None)
                return
            caps = scan_st["caps"]
            xml, src, fmt = escl_settings_xml(scan_o, caps)
            folder = scan_o.get("folder") or escl_scan_dir()
            stem = "%s_%s" % (re.sub(r"[^\w\-]+", "_", scan_o.get("prefix") or "Scan").strip("_")
                              or "Scan", dt.datetime.now().strftime("%Y%m%d_%H%M%S"))
            ext = ESCL_FMT_EXT.get(fmt, ".bin")
            scan_st.update(busy=True, stop=False)
            scan_msg.set("Scanne (%s, %s) ..." % (ESCL_SRC_TXT.get(src, src),
                                                 ESCL_FMT_TXT.get(fmt, fmt)))
            log("Scan gestartet: %s" % " ".join(xml.split()))
            ip = state["ip"]

            def work():
                try:
                    cl = EsclClient(ip, timeout=cfg.get("timeout", 3) + 3, base=scan_st["base"])
                    files = cl.scan(xml, folder, stem, ext, single=(src == "Platen"),
                                    progress=lambda t: ui(lambda: scan_msg.set(t)),
                                    stop=lambda: scan_st["stop"])
                    merged = False
                    if len(files) > 1 and fmt == "application/pdf" and scan_o.get("merge_pdf"):
                        tgt = os.path.join(folder, stem + ".pdf")
                        tmp = tgt + ".tmp"
                        if escl_merge_pdf(files, tmp):
                            os.replace(tmp, tgt)
                            merged, files = True, [tgt]
                    err = None
                except Exception as e:
                    files, err, merged = [], str(e), False

                def apply():
                    scan_st["busy"] = False
                    if err:
                        scan_msg.set("Scan fehlgeschlagen: %s" % err)
                        log("Scan fehlgeschlagen: %s" % err)
                        return
                    if not files:
                        scan_msg.set("Keine Seite empfangen (abgebrochen oder Einzug leer).")
                        return
                    scan_st["files"] = files + scan_st["files"]
                    for p in files:
                        scan_list.insert(0, p)
                    scan_msg.set("Fertig: %d Datei(en)%s in %s" % (
                        len(files), " (zu einer PDF zusammengefasst)" if merged else "", folder))
                    log("Scan fertig: %s" % ", ".join(files))
                    if scan_o.get("open_after"):
                        scan_open(files[0])
                ui(apply)
            submit(work)

        def scan_stop():
            if scan_st["busy"]:
                scan_st["stop"] = True
                scan_msg.set("Breche ab ...")

        sbtn = tk.Frame(sset, bg=CARD)
        sbtn.pack(fill="x", padx=14, pady=(6, 4))
        ttk.Button(sbtn, text="Scannen", style="EP.Accent.TButton",
                   command=scan_start).pack(side="left")
        ttk.Button(sbtn, text="Abbrechen", style="EP.Ghost.TButton",
                   command=scan_stop).pack(side="left", padx=6)
        ttk.Button(sbtn, text="Speichern", style="EP.Ghost.TButton",
                   command=scan_save).pack(side="left", padx=6)
        ttk.Button(sbtn, text="Standardwerte", style="EP.Ghost.TButton",
                   command=scan_defaults).pack(side="left", padx=6)
        ttk.Button(sbtn, text="Ordner oeffnen", style="EP.Ghost.TButton",
                   command=lambda: (os.makedirs(scan_o.get("folder") or escl_scan_dir(),
                                                exist_ok=True),
                                    scan_open(scan_o.get("folder") or escl_scan_dir()))
                   ).pack(side="left", padx=6)
        tk.Label(sset, text="Letzte Scans (Doppelklick oeffnet)", bg=CARD, fg=MUTED,
                 font=(FONT, 9)).pack(anchor="w", padx=14, pady=(6, 0))
        scan_list = tk.Listbox(sset, height=4, bg="#2C2C2E", fg=TEXT, relief="flat",
                               font=(FONT, 9), highlightthickness=0,
                               selectbackground=ACCENT)
        scan_list.pack(fill="x", padx=14, pady=(2, 12))
        scan_list.bind("<Double-Button-1>", lambda _e: scan_open(scan_list.get(
            scan_list.curselection()[0])) if scan_list.curselection() else None)

        # ---- v1.19.0: Web-Config-Karte (Scan- und Druck-Einstellungen im Geraet) ----
        def wc_card(parent, title, note, words, what):
            swc = card(parent, title)
            s_note(swc, note)
            wcs = {"pages": [], "url": None, "form": None, "rows": []}
            wrow2 = tk.Frame(swc, bg=CARD)
            wrow2.pack(fill="x", padx=14, pady=4)
            page_var = tk.StringVar(value="")
            page_cb = ttk.Combobox(wrow2, textvariable=page_var, state="readonly", width=40, values=[])
            wcs_msg = tk.StringVar(value="")
            wbox = tk.Frame(swc, bg=CARD)

            def wcs_base():
                if admin.get("login_page"):
                    b = admin["login_page"].split("/", 3)
                    return b[0] + "//" + b[2]
                return "%s://%s" % (ep_scheme(cfg), state["ip"])

            def wcs_search():
                if not admin.get("ok"):
                    wcs_msg.set("Erst als Admin anmelden ...")
                    admin_login(after=lambda ok: wcs_search() if ok else wcs_msg.set(
                        "Admin-Anmeldung fehlgeschlagen - Passwort im Reiter Einstellungen pruefen."))
                    return
                sess, base = admin["session"], wcs_base()
                wcs_msg.set("Durchsuche die Web Config nach %s-Seiten ..." % what)

                def work():
                    pages, n = ep_wc_find_pages(sess, base, words=words, timeout=cfg.get("timeout", 3) + 3,
                                                start=admin.get("login_page") or None)

                    def apply():
                        wcs["pages"] = pages
                        page_cb.configure(values=["%s   [%s]" % (t or "Seite", u.split("://", 1)[-1])
                                                  for u, t in pages])
                        if pages:
                            page_cb.current(0)
                            wcs_msg.set("%d %s-Seiten gefunden (%d Seiten geprueft) - Seite waehlen "
                                        "und 'Seite laden'." % (len(pages), what, n))
                            wcs_load()
                        else:
                            wcs_msg.set("Keine %s-Seite mit Formular gefunden (%d Seiten geprueft). "
                                        "Web Config im Browser oeffnen." % (what, n))
                        log("Web Config %s-Seiten: %d" % (what, len(pages)))
                    ui(apply)
                submit(work)

            def wcs_render():
                for w in wbox.winfo_children():
                    w.destroy()
                wcs["rows"] = []
                form = wcs["form"]
                if not form:
                    return
                done_radio = set()
                for fl in form["fields"]:
                    k, nm = fl["kind"], fl.get("name")
                    if not nm or k in ("hidden", "submit", "button", "image", "reset", "file"):
                        continue
                    if k == "radio":
                        if nm in done_radio:
                            continue
                        done_radio.add(nm)
                    r = tk.Frame(wbox, bg=CARD)
                    r.pack(fill="x", pady=1)
                    label = (fl.get("label") or nm)[:56]
                    tk.Label(r, text=label, bg=CARD, fg=TEXT, font=(FONT, 9), width=30,
                             anchor="w").pack(side="left")
                    st = "disabled" if fl.get("disabled") else "normal"
                    if k == "checkbox":
                        var = tk.BooleanVar(value=bool(fl.get("checked")))
                        tk.Checkbutton(r, variable=var, bg=CARD, fg=TEXT, activebackground=CARD,
                                       activeforeground=TEXT, selectcolor="#2C2C2E",
                                       state=st).pack(side="left")
                        wcs["rows"].append({"kind": "checkbox", "name": nm, "value": fl.get("value"),
                                            "var": var})
                    elif k == "select":
                        opts = [(o["text"] or o["value"] or "", o["value"]) for o in fl["options"]]
                        cur = next((t for t, vv in opts if vv == fl.get("value")),
                                   opts[0][0] if opts else "")
                        var = tk.StringVar(value=cur)
                        ttk.Combobox(r, textvariable=var, state="readonly" if st == "normal" else
                                     "disabled", width=28, values=[t for t, _v in opts]).pack(side="left")
                        wcs["rows"].append({"kind": "select", "name": nm, "opts": opts, "var": var})
                    elif k == "radio":
                        grp = [g for g in form["fields"] if g["kind"] == "radio" and g.get("name") == nm]
                        cur = next((g for g in grp if g.get("checked")), grp[0])
                        var = tk.StringVar(value=cur.get("value"))
                        for g in grp:
                            tk.Radiobutton(r, text=(g.get("after") or g.get("value") or "?")[:18],
                                           variable=var, value=g.get("value"), bg=CARD, fg=TEXT,
                                           selectcolor="#2C2C2E", activebackground=CARD,
                                           font=(FONT, 8)).pack(side="left")
                        wcs["rows"].append({"kind": "radio", "name": nm, "var": var})
                    else:
                        var = tk.StringVar(value=fl.get("value", ""))
                        tk.Entry(r, textvariable=var, width=30, relief="flat", bg="#2C2C2E", fg=TEXT,
                                 insertbackground=TEXT, font=(FONT, 9), state=st,
                                 show="*" if k == "password" else "").pack(side="left", ipady=2)
                        wcs["rows"].append({"kind": "txt", "name": nm, "var": var})
                wcs_msg.set("%d Einstellungen auf %s" % (len(wcs["rows"]), wcs["url"]))

            def wcs_load():
                i = page_cb.current()
                if i < 0 or i >= len(wcs["pages"]):
                    wcs_msg.set("Erst '%s-Seiten suchen'." % what)
                    return
                url = wcs["pages"][i][0]
                sess = admin["session"]
                wcs_msg.set("Lade %s ..." % url)

                def work():
                    try:
                        r = sess.get(url, timeout=cfg.get("timeout", 3) + 5, verify=False)
                        forms = ep_wc_edit_forms(r.text)
                        err = None if forms else "Seite hat kein aenderbares Formular"
                        real = r.url
                    except Exception as e:
                        forms, err, real = [], str(e), url

                    def apply():
                        if err:
                            wcs["form"] = None
                            wcs_render()
                            wcs_msg.set("Nicht ladbar: %s" % err)
                            return
                        wcs["url"] = real
                        wcs["form"] = max(forms, key=lambda f: len(f["fields"]))
                        wcs_render()
                    ui(apply)
                submit(work)

            def wcs_apply():
                if not wcs["form"]:
                    wcs_msg.set("Erst eine Seite laden.")
                    return
                if not messagebox.askyesno("%s-Einstellungen" % what, "Geaenderte Einstellungen dieser "
                                           "Seite jetzt in den Drucker schreiben?"):
                    return
                vals = {}
                for r in wcs["rows"]:
                    if r["kind"] == "checkbox":
                        vals[("cb", r["name"], r["value"])] = bool(r["var"].get())
                    elif r["kind"] == "select":
                        vals[("sel", r["name"])] = next((vv for t, vv in r["opts"]
                                                         if t == r["var"].get()), r["var"].get())
                    elif r["kind"] == "radio":
                        vals[("radio", r["name"])] = r["var"].get()
                    else:
                        vals[("txt", r["name"])] = r["var"].get()
                sess, page, form = admin["session"], wcs["url"], wcs["form"]
                wcs_msg.set("Schreibe Einstellungen ...")

                def work():
                    try:
                        rr = ep_wc_submit(sess, page, form, vals, timeout=cfg.get("timeout", 3) + 8)
                        msg = "HTTP %s" % rr.status_code
                        conf = [f2 for f2 in _ep_parse_full(rr.text).forms
                                if not any(x["kind"] in ("checkbox", "password", "text")
                                           for x in f2["fields"])
                                and not any(k in (f2.get("action") or "").lower()
                                            for k in ("logout", "logoff", "lang", "reset", "reboot",
                                                      "initial"))
                                and any(x["kind"] == "submit" and any(
                                    w in ("%s %s" % (x.get("value") or "", x.get("name") or "")).lower()
                                    for w in ("ok", "setzen", "apply", "confirm", "uebernehm",
                                              "bestaet", "next", "weiter")) for x in f2["fields"])]
                        rr2 = None
                        if conf:
                            rr2 = ep_wc_submit(sess, rr.url, conf[0], {},
                                               timeout=cfg.get("timeout", 3) + 8)
                            msg += ", Bestaetigung HTTP %s" % rr2.status_code
                        ok = rr.status_code < 400 and (rr2 is None or rr2.status_code < 400)
                    except Exception as e:
                        ok, msg = False, str(e)

                    def apply():
                        wcs_msg.set(("Uebernommen (%s) - Seite neu geladen." if ok else
                                     "NICHT uebernommen (%s).") % msg)
                        log("%s-Einstellungen Web Config: %s" % (what, msg))
                        if ok:
                            wcs_load()
                    ui(apply)
                submit(work)

            ttk.Button(wrow2, text="%s-Seiten suchen" % what, style="EP.Accent.TButton",
                       command=wcs_search).pack(side="left")
            page_cb.pack(side="left", padx=6)
            page_cb.bind("<<ComboboxSelected>>", lambda _e: wcs_load())
            tk.Label(swc, textvariable=wcs_msg, bg=CARD, fg=THEME["acc"], font=(FONT, 9, "bold"),
                     justify="left", wraplength=540).pack(anchor="w", padx=14)
            wbox.pack(fill="x", padx=14, pady=6)
            wrow3 = tk.Frame(swc, bg=CARD)
            wrow3.pack(fill="x", padx=14, pady=(4, 12))
            ttk.Button(wrow3, text="Seite neu laden", style="EP.Ghost.TButton",
                       command=wcs_load).pack(side="left")
            ttk.Button(wrow3, text="Uebernehmen", style="EP.Accent.TButton",
                       command=wcs_apply).pack(side="left", padx=6)
            ttk.Button(wrow3, text="Web Config im Browser", style="EP.Ghost.TButton",
                       command=lambda: open_webcfg()).pack(side="left", padx=6)
        wc_card(scv, "Scan-Einstellungen im Geraet (Web Config, als Admin)",
                "Sucht in der Web Config alle Seiten zum Scannen (Netzwerkscan, WSD-Scan, "
                "Document Capture Pro, Kontakte / Ziele, Voreinstellungen fuer Scan in "
                "Netzwerkordner / E-Mail / Cloud, AirPrint/eSCL). Die gewaehlte Seite wird mit "
                "allen Feldern angezeigt; 'Uebernehmen' schreibt die Aenderungen in den Drucker. "
                "Braucht das Admin-Passwort (Reiter Einstellungen).", EP_WC_SCAN_WORDS, "Scan")
        show_caps()
        scan_render()

        # LAYER - DRUCK-EINSTELLUNGEN  (v1.19.0)
        f = tk.Frame(content, bg=BG); frames["druckeinst"] = f
        pv = make_scroll(f)
        pr_o = dict(EP_PR_DEFAULT_OPTS)
        pr_o.update(cfg.get("print_opts") or {})
        pr_st = {"caps": cfg.get("print_caps"), "busy": False}

        pinfo = card(pv, "Drucker (IPP) - was das Geraet kann")
        s_note(pinfo, "Liest ueber IPP (Port 631) alle Druck-Faehigkeiten aus dem Drucker: Papiergroessen, "
               "Papierfaecher, Papiersorten, beidseitig, Farbe, Qualitaet, Ausrichtung, Skalierung, "
               "Aufloesung und die Dateiformate, die er direkt drucken kann.")
        pv_info = {}
        for key, label in [("model", "Modell"), ("formats", "Dateiformate"), ("media", "Papiergroessen"),
                           ("source", "Papierfaecher"), ("type", "Papiersorten"), ("sides", "Beidseitig"),
                           ("color", "Farbe"), ("quality", "Qualitaet"), ("res", "Aufloesungen")]:
            pv_info[key] = tk.StringVar(value="-")
            kv_row(pinfo, label, pv_info[key])
        pr_msg = tk.StringVar(value="")
        tk.Label(pinfo, textvariable=pr_msg, bg=CARD, fg=THEME["acc"], font=(FONT, 9, "bold"),
                 justify="left", wraplength=540).pack(anchor="w", padx=14, pady=(4, 0))
        prow1 = tk.Frame(pinfo, bg=CARD)
        prow1.pack(fill="x", padx=14, pady=(6, 12))

        def pr_show_caps():
            c = pr_st["caps"]
            if not c:
                for v_ in pv_info.values():
                    v_.set("-")
                pv_info["model"].set("-  (noch nicht geladen)")
                return
            pv_info["model"].set(c.get("model") or "-")
            pv_info["formats"].set(", ".join(ESCL_FMT_TXT.get(x, x) for x in c["formats"]) or "-")
            pv_info["media"].set("%d (z.B. %s)" % (len(c["media"]), ", ".join(
                ep_media_text(m).split("  ")[0] for m in c["media"][:6])) if c["media"] else "-")
            pv_info["source"].set(", ".join(EP_PR_SOURCE.get(x, x) for x in c["source"]) or "-")
            pv_info["type"].set("%d Sorten" % len(c["type"]) if c["type"] else "-")
            pv_info["sides"].set("ja" if any(x.startswith("two") for x in c["sides"]) else "nein")
            pv_info["color"].set(", ".join(EP_PR_COLOR.get(x, x) for x in c["color"]) or "-")
            pv_info["quality"].set(", ".join(EP_PR_QUALITY.get(x, str(x)) for x in c["quality"]) or "-")
            pv_info["res"].set(", ".join("%dx%d dpi" % tuple(r) if r[0] != r[1] else "%d dpi" % r[0]
                                         for r in c["res"]) or "-")

        def pr_load_caps(after=None):
            ip = state["ip"]
            pr_msg.set("Lese Druck-Faehigkeiten von %s ..." % ip)

            def work():
                try:
                    caps, msg = ep_print_caps(ip, cfg.get("ipp_base_path", "/ipp/print"), cfg.get("ipp_tls", False),
                                              admin_pw=cfg.get("admin_password", ""),
                                              timeout=cfg.get("timeout", 3) + 4)
                except Exception as e:
                    caps, msg = None, str(e)

                def apply():
                    if caps:
                        pr_st["caps"] = caps
                        cfg["print_caps"] = caps
                        ep_save_config(cfg)
                        pr_show_caps()
                        pr_render()
                        pr_msg.set("Faehigkeiten geladen (%s)." % (caps.get("via") or ip))
                        log("Drucker: Druck-Faehigkeiten geladen")
                    else:
                        pr_msg.set("Nicht lesbar: %s" % msg)
                        log("Drucker: Druck-Faehigkeiten: %s" % msg)
                    if after:
                        after(bool(caps))
                ui(apply)
            submit(work)

        ttk.Button(prow1, text="Druck-Faehigkeiten laden", style="EP.Accent.TButton",
                   command=pr_load_caps).pack(side="left")

        pset = card(pv, "Druck-Einstellungen")
        s_note(pset, "Gelten fuer 'Datei drucken' und 'Testseite'. Es erscheint nur, was der Drucker meldet. "
               "'Vorgabe des Druckers' laesst den Wert weg - dann gilt die Einstellung im Geraet.")
        pbox = tk.Frame(pset, bg=CARD)
        pbox.pack(fill="x", padx=14, pady=4)
        DEF = "Vorgabe des Druckers"

        def p_row(label):
            r = tk.Frame(pbox, bg=CARD)
            r.pack(fill="x", pady=2)
            tk.Label(r, text=label, bg=CARD, fg=TEXT, font=(FONT, 10), width=22, anchor="w").pack(side="left")
            return r

        def p_combo(label, key, pairs):
            pairs = [("", DEF)] + pairs
            r = p_row(label)
            cur = next((t for v_, t in pairs if v_ == str(pr_o.get(key, ""))), DEF)
            var = tk.StringVar(value=cur)
            cb = ttk.Combobox(r, textvariable=var, state="readonly", width=30, values=[t for _v, t in pairs])
            cb.pack(side="left")
            cb.bind("<<ComboboxSelected>>", lambda _e: pr_o.__setitem__(
                key, next((v_ for v_, t in pairs if t == var.get()), "")))

        def pr_render():
            for w in pbox.winfo_children():
                w.destroy()
            c = pr_st["caps"]
            if not c:
                tk.Label(pbox, text="Erst 'Druck-Faehigkeiten laden'.", bg=CARD, fg=WARN,
                         font=(FONT, 10)).pack(anchor="w", pady=4)
                return
            dflt = c.get("default", {})

            def tag(v_, txt):
                return txt + ("  (Vorgabe)" if str(v_) == str(dflt.get(cur_key[0], "")) else "")
            cur_key = [""]
            for key, label, lst, names in (
                    ("source", "Papierfach", c["source"], EP_PR_SOURCE),
                    ("media", "Papiergroesse", c["media"], None),
                    ("type", "Papiersorte", c["type"], EP_PR_TYPE),
                    ("sides", "Beidseitig", c["sides"], EP_PR_SIDES),
                    ("color", "Farbe", c["color"], EP_PR_COLOR),
                    ("quality", "Qualitaet", c["quality"], EP_PR_QUALITY),
                    ("orient", "Ausrichtung", c["orient"], EP_PR_ORIENT),
                    ("scaling", "Skalierung", c["scaling"], EP_PR_SCALING),
                    ("res", "Aufloesung", ["%dx%d" % tuple(r) for r in c["res"]], None),
                    ("bin", "Ausgabefach", c["bin"] if len(c["bin"]) > 1 else [], None)):
                if not lst:
                    continue
                cur_key[0] = key
                pairs = []
                for v_ in lst:
                    if key == "media":
                        t = ep_media_text(v_)
                    elif key == "res":
                        x, y = v_.split("x")
                        t = "%s dpi" % x if x == y else "%s x %s dpi" % (x, y)
                    else:
                        t = names.get(v_, str(v_)) if names else str(v_)
                    pairs.append((str(v_), tag(v_, t)))
                p_combo(label, key, pairs)
            r = p_row("Kopien")
            var = tk.StringVar(value=str(pr_o.get("copies") or "1"))
            tk.Spinbox(r, from_=1, to=max(1, int(c.get("copies_max") or 1)), textvariable=var, width=6,
                       bg="#2C2C2E", fg=TEXT, buttonbackground="#3A3A3C", relief="flat",
                       insertbackground=TEXT, font=(FONT, 10)).pack(side="left")
            var.trace_add("write", lambda *_a: pr_o.__setitem__("copies", var.get().strip() or "1"))
            tk.Label(r, text="max. %d" % int(c.get("copies_max") or 1), bg=CARD, fg=MUTED,
                     font=(FONT, 9)).pack(side="left", padx=8)
            if c.get("fallback"):
                s_note(pbox, "Standardwerte.", WARN)

        def pr_save(quiet=False):
            cfg["print_opts"] = dict(pr_o)
            ok = ep_save_config(cfg)
            if not quiet:
                pr_msg.set("Druck-Einstellungen gespeichert." if ok else "Speichern fehlgeschlagen!")

        def pr_defaults():
            pr_o.clear()
            pr_o.update(EP_PR_DEFAULT_OPTS)
            pr_render()
            pr_msg.set("Alles auf 'Vorgabe des Druckers' - 'Speichern' merkt es sich.")

        def pr_send(data, fmt, name):
            if pr_st["busy"]:
                return
            c = pr_st["caps"]
            extra = ep_print_job_attrs(pr_o, c)
            pr_st["busy"] = True
            pr_msg.set("Sende '%s' (%s, %d kB) ..." % (name, ESCL_FMT_TXT.get(fmt, fmt), len(data) // 1024))
            ip = state["ip"]

            def work():
                try:
                    res = ep_ipp_op_auto(ip, "Print-Job", cfg.get("ipp_base_path", "/ipp/print"),
                                         cfg.get("ipp_tls", False), admin_pw=cfg.get("admin_password", ""),
                                         timeout=max(20, cfg.get("timeout", 3) * 5), extra=extra,
                                         document=data, doc_format=fmt, job_name=name[:60])
                except Exception as e:
                    res = {"ok": False, "msg": str(e)}

                def apply():
                    pr_st["busy"] = False
                    jid = next((j.get("job-id") for j in (res.get("jobs") or []) if j.get("job-id")), None)
                    pr_msg.set(("Gedruckt - Auftrag %s angenommen." % (jid or "")) if res.get("ok")
                               else "Nicht gedruckt: %s" % res.get("msg"))
                    log("Drucken '%s': %s" % (name, res.get("msg")))
                ui(apply)
            submit(work)

        def pr_file():
            c = pr_st["caps"]
            if not c:
                pr_load_caps(after=lambda ok: pr_file() if ok else None)
                return
            pr_save(quiet=True)
            exts = [e for fm in c["formats"] for e in EP_PR_FMT_EXT.get(fm, ())]
            if not exts:
                pr_msg.set("Der Drucker meldet kein Dateiformat, das direkt gedruckt werden kann.")
                return
            p = filedialog.askopenfilename(title="Datei drucken", filetypes=[
                ("Druckbare Dateien", " ".join("*" + e for e in exts)), ("Alle Dateien", "*.*")])
            if not p:
                return
            ext = os.path.splitext(p)[1].lower()
            fmt = next((fm for fm in c["formats"] if ext in EP_PR_FMT_EXT.get(fm, ())), None)
            if not fmt:
                pr_msg.set("Dieses Format kann der Drucker nicht direkt drucken (%s)." % ext)
                return
            try:
                with open(p, "rb") as fh:
                    data = fh.read()
            except Exception as e:
                pr_msg.set("Datei nicht lesbar: %s" % e)
                return
            pr_send(data, fmt, os.path.basename(p))

        def pr_test():
            c = pr_st["caps"]
            if not c:
                pr_load_caps(after=lambda ok: pr_test() if ok else None)
                return
            if "application/pdf" not in c["formats"]:
                pr_msg.set("Testseite braucht PDF-Druck - der Drucker meldet kein PDF. Statusblatt unter "
                           "Wartung drucken.")
                return
            pr_save(quiet=True)
            lines = ["Studio Control App - Testseite", "Drucker: %s (%s)" % (c.get("model") or "-", state["ip"]),
                     "Zeit: %s" % dt.datetime.now().strftime("%d.%m.%Y %H:%M:%S")]
            for key, names in (("source", EP_PR_SOURCE), ("media", None), ("type", EP_PR_TYPE),
                               ("sides", EP_PR_SIDES), ("color", EP_PR_COLOR), ("quality", EP_PR_QUALITY)):
                v_ = pr_o.get(key) or ""
                t = ("Vorgabe des Druckers" if not v_ else ep_media_text(v_) if key == "media"
                     else names.get(int(v_) if key == "quality" else v_, v_))
                lines.append("%s: %s" % (key, t))
            lines.append("(c) 2026 T. Pfeiffer")
            pr_send(ep_test_pdf(lines), "application/pdf", "Testseite Studio Control")

        pbtn = tk.Frame(pset, bg=CARD)
        pbtn.pack(fill="x", padx=14, pady=(6, 12))
        ttk.Button(pbtn, text="Datei drucken ...", style="EP.Accent.TButton", command=pr_file).pack(side="left")
        ttk.Button(pbtn, text="Testseite", style="EP.Ghost.TButton", command=pr_test).pack(side="left", padx=6)
        ttk.Button(pbtn, text="Speichern", style="EP.Ghost.TButton", command=pr_save).pack(side="left", padx=6)
        ttk.Button(pbtn, text="Vorgabe des Druckers", style="EP.Ghost.TButton",
                   command=pr_defaults).pack(side="left", padx=6)

        wc_card(pv, "Druck- und Geraete-Einstellungen im Geraet (Web Config, als Admin)",
                "Sucht in der Web Config alle Seiten fuer den Drucker selbst: Papierquellen-Einstellungen, "
                "Druckeinstellungen, Energie / Ruhezustand / Ausschalt-Timer, Ton, Bedienfeld und Anzeige, "
                "Datum/Uhrzeit, Leise-Modus, AirPrint/IPP. Seite waehlen, Felder aendern, 'Uebernehmen'. "
                "Braucht das Admin-Passwort (Reiter Einstellungen).", EP_WC_PRINT_WORDS, "Druck")
        pr_show_caps()
        pr_render()

        f = tk.Frame(content, bg=BG); frames["wartung"] = f
        mv = make_scroll(f)

        def note(parent, text, color=None):
            tk.Label(parent, text=text, bg=CARD, fg=color or MUTED, font=(FONT, 9),
                     justify="left", wraplength=700).pack(anchor="w", padx=14, pady=(0, 6))

        def btn_row(parent):
            r = tk.Frame(parent, bg=CARD)
            r.pack(fill="x", padx=14, pady=(2, 10))
            return r

        maint_state = {"last_clean": 0.0, "clean_count": 0, "watch": 0}
        TRANSPORTS = [("auto", "Automatisch (LPR > IPP > RAW)"),
                      ("ipp", "IPP Port 631"),
                      ("lpr", "LPR Port 515"),
                      ("raw", "RAW Port 9100")]
        transport_var = tk.StringVar(value=dict(TRANSPORTS).get(
            cfg.get("maint_transport", "auto"), TRANSPORTS[0][1]))
        maint_status = tk.StringVar(value="")

        def transport_key():
            lbl = transport_var.get()
            for k, t in TRANSPORTS:
                if t == lbl:
                    return k
            return "auto"

        def ipp_kw():
            return dict(base_path=cfg.get("ipp_base_path", "/ipp/print"),
                        tls=bool(cfg.get("ipp_tls", False)),
                        admin_pw=cfg.get("admin_password", ""))

        # ---- Druckerstatus (SNMP EPSON-CTRL "st") ----
        sc = card(mv, "Druckerstatus (direkt vom Drucker, SNMP)")
        st_vars = {}
        for key in ("Status", "Fehler", "Warnungen", "Tinte", "Wartungsbox",
                    "Papierstau", "Blattzaehler", "Reinigungszeit", "Schnittstelle",
                    "Seriennummer"):
            st_vars[key] = tk.StringVar(value="-")
            kv_row(sc, key, st_vars[key])

        def show_status(d):
            for k, var in st_vars.items():
                var.set(d.get(k, "-"))

        def read_status(after=None):
            ip = state["ip"]
            comm = cfg.get("snmp_community", "public")
            tmo = cfg.get("timeout", 3)

            def work():
                try:
                    d = ep_get_status(ip, comm, timeout=tmo)
                    err = None
                except Exception as e:
                    d, err = {}, e

                def apply(d=d, err=err):
                    if err is not None:
                        st_vars["Status"].set("nicht lesbar: %s" % _short(err))
                        log("SNMP-Status (EPSON-CTRL st): %s" % _short(err))
                    else:
                        show_status(d)
                    if after:
                        after(d, err)
                ui(apply)
            submit(work)
        r = btn_row(sc)
        ttk.Button(r, text="Status lesen", style="EP.Accent.TButton",
                   command=lambda: read_status()).pack(side="left")

        def watch(label, n=0, seen=None):
            """Nach einem Wartungsbefehl 30 s lang alle 3 s den Status lesen und
            melden, ob der Drucker reagiert (z.B. 'Reinigung laeuft')."""
            seen = seen if seen is not None else set()
            token = maint_state["watch"]

            def after(d, err):
                if token != maint_state["watch"]:
                    return
                stv = d.get("Status") if d else None
                if stv and stv not in seen:
                    seen.add(stv)
                    log("%s - Druckerstatus: %s" % (label, stv))
                if d and d.get("_status_code") in (0x01, 0x02, 0x07, 0x0F):
                    maint_status.set("%s: Drucker reagiert (%s)" % (label, stv))
                    maint_state["reacted"] = True
                if n < 10:
                    root.after(3000, lambda: watch(label, n + 1, seen))
                elif not maint_state.get("reacted"):
                    maint_status.set("%s: Job angenommen, aber keine Statusaenderung "
                                     "gesehen - Sendeweg wechseln?" % label)
            read_status(after)

        def maint(key):
            labels = {"nozzle": "Duesentest", "clean": "Druckkopfreinigung",
                      "power": "POWER-Reinigung", "vi": "Statusblatt"}
            label = labels[key]
            extra = ""
            if key in ("clean", "power"):
                extra = ("\n\nDie Reinigung verbraucht Tinte. Erst einen Duesentest "
                         "machen und nur reinigen, wenn Linien fehlen.")
                if key == "power":
                    extra += ("\n\nPOWER-Reinigung verbraucht SEHR viel Tinte und fuellt "
                              "die Wartungsbox. Nur wenn normale Reinigung nicht hilft.")
                if time.time() - maint_state["last_clean"] < 600 and maint_state["clean_count"] >= 2:
                    extra += ("\n\nACHTUNG: Bereits %d Reinigungen in den letzten 10 min. "
                              "Epson empfiehlt danach ca. 6 h Pause." % maint_state["clean_count"])
            if not messagebox.askyesno(label, "%s am Drucker %s ausloesen?%s"
                                       % (label, state["ip"], extra)):
                return
            if key in ("clean", "power"):
                if time.time() - maint_state["last_clean"] > 600:
                    maint_state["clean_count"] = 0
                maint_state["clean_count"] += 1
                maint_state["last_clean"] = time.time()
            data = {"nozzle": ep_seq_nozzle, "vi": ep_seq_versioninfo,
                    "clean": lambda: ep_seq_clean(0, False),
                    "power": lambda: ep_seq_clean(0, True)}[key]()
            tr = transport_key()
            cfg["maint_transport"] = tr
            ip = state["ip"]
            maint_status.set("%s wird gesendet ..." % label)

            kw = ipp_kw()

            def work():
                ok, msg = ep_maint_send(ip, data, tr, kw)

                def apply():
                    log(("OK  " if ok else "FEHLER  ") + "%s: %s" % (label, msg))
                    if ok:
                        maint_status.set("%s gesendet - beobachte Druckerstatus ..." % label)
                        maint_state["watch"] += 1
                        maint_state["reacted"] = False
                        root.after(1500, lambda: watch(label))
                    else:
                        maint_status.set("%s FEHLGESCHLAGEN: %s" % (label, msg))
                ui(apply)
            submit(work)

        mc = card(mv, "Wartung (wie am Bedienfeld: Einstellungen > Wartung)")
        note(mc, "A4-Normalpapier einlegen - Duesentest und Statusblatt werden gedruckt. "
             "Nach jedem Befehl liest das Programm 30 s lang den Druckerstatus und zeigt "
             "hier, ob der Drucker reagiert.")
        trow = tk.Frame(mc, bg=CARD)
        trow.pack(fill="x", padx=14, pady=(0, 6))
        tk.Label(trow, text="Sendeweg:", bg=CARD, fg=MUTED, font=(FONT, 10)).pack(side="left")
        ttk.Combobox(trow, textvariable=transport_var, state="readonly", width=28,
                     values=[t for _k, t in TRANSPORTS]).pack(side="left", padx=8)
        r = btn_row(mc)
        ttk.Button(r, text="Duesentest drucken", style="EP.Accent.TButton",
                   command=lambda: maint("nozzle")).pack(side="left", padx=(0, 6))
        ttk.Button(r, text="Druckkopfreinigung", style="EP.Accent.TButton",
                   command=lambda: maint("clean")).pack(side="left", padx=6)
        ttk.Button(r, text="Power-Reinigung", style="EP.Ghost.TButton",
                   command=lambda: maint("power")).pack(side="left", padx=6)
        ttk.Button(r, text="Statusblatt drucken", style="EP.Ghost.TButton",
                   command=lambda: maint("vi")).pack(side="left", padx=6)

        def paper_feed():
            if not messagebox.askyesno("Papierfuehrung reinigen",
                                       "Ein leeres Blatt durchziehen (Papierfuehrung "
                                       "reinigen)?\nVorher Normalpapier einlegen."):
                return
            ip = state["ip"]
            tr = transport_key()
            kw = ipp_kw()

            def work():
                ok, msg = ep_maint_send(ip, EP_INIT + b"\x0c", tr, kw)
                ui(lambda: (log(("OK  Leerblatt - " if ok else "FEHLER  ") + msg),
                            maint_status.set(("Leerblatt gesendet: " if ok else "FEHLER: ") + msg)))
            submit(work)
        r = btn_row(mc)
        ttk.Button(r, text="Papierfuehrung reinigen (Leerblatt)", style="EP.Ghost.TButton",
                   command=paper_feed).pack(side="left")
        tk.Label(mc, textvariable=maint_status, bg=CARD, fg=THEME["acc"],
                 font=(FONT, 10, "bold"), justify="left", wraplength=700
                 ).pack(anchor="w", padx=14, pady=(0, 6))
        note(mc, "Befehlsfolgen wie das Open-Source-Tool epson_print_conf. 'Automatisch' "
             "probiert LPR (515), dann IPP (631), dann RAW (9100) - Fehler 10061 heisst: "
             "dieser Port ist am Drucker abgeschaltet (Web Config > Netzwerk > Protokoll).",
             THEME["warn"])

        # ---- Druckauftraege / Druckersteuerung per IPP ----
        jc = card(mv, "Druckauftraege & Druckersteuerung (IPP)")
        jrow = tk.Frame(jc, bg=CARD)
        jrow.pack(fill="both", padx=14, pady=(2, 6))
        jcols = ("ID", "Name", "Status", "Benutzer", "kB")
        jtv = ttk.Treeview(jrow, columns=jcols, show="headings", height=6)
        for c, w in zip(jcols, (60, 300, 120, 140, 60)):
            jtv.heading(c, text=c)
            jtv.column(c, width=w, anchor="w")
        jtv.pack(side="left", fill="both", expand=True)
        jsb = ttk.Scrollbar(jrow, orient="vertical", command=jtv.yview)
        jtv.configure(yscrollcommand=jsb.set)
        jsb.pack(side="right", fill="y")
        job_status = tk.StringVar(value="")
        tk.Label(jc, textvariable=job_status, bg=CARD, fg=THEME["acc"],
                 font=(FONT, 9, "bold")).pack(anchor="w", padx=14)

        def ipp(op_name, job_id=None, after=None, extra=b""):
            ip = state["ip"]
            bp = cfg.get("ipp_base_path", "/ipp/print")
            tls = bool(cfg.get("ipp_tls", False))
            pw = cfg.get("admin_password", "")
            job_status.set("%s ..." % op_name)

            def work():
                res = ep_ipp_op_auto(ip, op_name, bp, tls, job_id=job_id, admin_pw=pw,
                                     extra=extra)
                if op_name == "Cancel-Jobs" and res.get("status") == 0x0501:
                    res = ep_ipp_op_auto(ip, "Purge-Jobs", bp, tls, admin_pw=pw)
                if res.get("via"):
                    res["msg"] += "  [%s]" % res["via"]

                def apply():
                    job_status.set("%s: %s" % (op_name, res["msg"]))
                    log(("OK  " if res["ok"] else "FEHLER  ") + "IPP %s: %s" % (op_name, res["msg"]))
                    if after:
                        after(res)
                ui(apply)
            submit(work)

        def show_jobs(res):
            jtv.delete(*jtv.get_children())
            for j in res.get("jobs", []):
                stv = j.get("job-state")
                jtv.insert("", "end", values=(
                    j.get("job-id", ""), j.get("job-name", ""),
                    EP_JOB_STATE.get(stv, stv), j.get("job-originating-user-name", ""),
                    j.get("job-k-octets", "")))
            if res["ok"]:
                job_status.set("%d offene(r) Auftrag/Auftraege" % len(res.get("jobs", [])))

        def refresh_jobs():
            ipp("Get-Jobs", after=show_jobs)

        def cancel_sel():
            sel = jtv.selection()
            if not sel:
                messagebox.showinfo("Auftrag", "Bitte einen Auftrag markieren.")
                return
            jid = jtv.item(sel[0])["values"][0]
            try:
                int(jid)
            except Exception:
                messagebox.showinfo("Auftrag", "Dieser Eintrag hat keine Auftrags-ID - "
                                    "bitte 'Alle abbrechen' verwenden.")
                return
            if not messagebox.askyesno("Auftrag abbrechen", "Auftrag %s abbrechen?" % jid):
                return
            ipp("Cancel-Job", job_id=jid, after=lambda r: root.after(800, refresh_jobs))

        def cancel_all():
            if not messagebox.askyesno("Alle abbrechen", "ALLE offenen Druckauftraege "
                                       "am Drucker abbrechen?"):
                return
            ipp("Cancel-Jobs", after=lambda r: root.after(800, refresh_jobs))

        r = btn_row(jc)
        ttk.Button(r, text="Auftraege laden", style="EP.Accent.TButton",
                   command=refresh_jobs).pack(side="left", padx=(0, 6))
        ttk.Button(r, text="Markierten abbrechen", style="EP.Ghost.TButton",
                   command=cancel_sel).pack(side="left", padx=6)
        ttk.Button(r, text="Alle abbrechen", style="EP.Ghost.TButton",
                   command=cancel_all).pack(side="left", padx=6)
        r = btn_row(jc)
        ttk.Button(r, text="Drucker pausieren", style="EP.Ghost.TButton",
                   command=lambda: ipp("Pause-Printer")).pack(side="left", padx=(0, 6))
        ttk.Button(r, text="Drucker fortsetzen", style="EP.Ghost.TButton",
                   command=lambda: ipp("Resume-Printer")).pack(side="left", padx=6)
        ttk.Button(r, text="Drucker identifizieren (Ton/Anzeige)", style="EP.Ghost.TButton",
                   command=lambda: ipp("Identify-Printer", extra=(
                       b"\x44" + struct.pack(">H", 16) + b"identify-actions"
                       + struct.pack(">H", 5) + b"sound"
                       + b"\x44" + struct.pack(">H", 0) + struct.pack(">H", 7) + b"display"))
                   ).pack(side="left", padx=6)
        note(jc, "Pause/Fortsetzen/Abbrechen anderer Benutzer kann das Admin-Passwort "
             "erfordern (Reiter Einstellungen). Antwort 'nicht unterstuetzt' = Funktion "
             "von der Drucker-Firmware nicht per IPP freigegeben.")

        # ---- Was nur am Bedienfeld / in Web Config geht ----
        pc = card(mv, "Weitere Bedienfeld-Funktionen")
        for t in (
            "Druckkopf-Ausrichtung, Power-Reinigung, Tintenpad-Status: nur am Bedienfeld "
            "(Einstellungen > Wartung) oder ueber die Epson-Treiber-Utility.",
            "Papiereinstellungen je Fach, Energiesparen/Ruhezeit, Ausschalt-Timer, Ton, "
            "Datum/Uhrzeit, WLAN/Wi-Fi Direct: Web Config > Erweiterte Einstellungen.",
            "Kopieren / Scannen / Fax: am Geraet bzw. Epson ScanSmart / Web Config (Fax-"
            "Einstellungen, Adressbuch).",
        ):
            note(pc, "• " + t, TEXT)
        r = btn_row(pc)
        ttk.Button(r, text="Web Config oeffnen", style="EP.Accent.TButton",
                   command=lambda: open_webcfg()).pack(side="left")

        # LAYER 5 - WEB CONFIG
        f = tk.Frame(content, bg=BG); frames["webconfig"] = f
        wv = make_scroll(f)
        fwc = card(wv, "Firmware & Update")
        fwrow0 = tk.Frame(fwc, bg=CARD)
        fwrow0.pack(fill="x", padx=14, pady=(0, 4))
        tk.Label(fwrow0, text="Aktuelle Firmware:", bg=CARD, fg=MUTED,
                 font=(FONT, 10), width=20, anchor="w").pack(side="left")
        fw_var = tk.StringVar(value="-")
        tk.Label(fwrow0, textvariable=fw_var, bg=CARD, fg=TEXT,
                 font=(FONT, 10, "bold"), anchor="w").pack(side="left")
        widgets["fw_var"] = fw_var
        tk.Label(fwc, text="Hinweis: Der WF-7830 meldet die Firmware ueber IPP meist "
                 "nicht. Verlaesslich steht sie in der Web Config (Device Management "
                 "> Firmware Update) bzw. am Bedienfeld.", bg=CARD, fg=MUTED,
                 font=(FONT, 9), justify="left", wraplength=700
                 ).pack(anchor="w", padx=14, pady=(0, 6))
        tk.Label(fwc, text="WARNUNG: Waehrend eines Firmware-Updates Geraet NICHT "
                 "ausschalten und Netzwerk/Strom nicht trennen. Ein abgebrochenes "
                 "Update kann den Drucker unbrauchbar machen.", bg=CARD, fg="#FF453A",
                 font=(FONT, 9, "bold"), justify="left", wraplength=700
                 ).pack(anchor="w", padx=14, pady=(0, 8))
        fwrow1 = tk.Frame(fwc, bg=CARD)
        fwrow1.pack(fill="x", padx=14, pady=4)
        tk.Label(fwrow1, text="Epson Firmware-Updater (EXE):", bg=CARD, fg=MUTED,
                 font=(FONT, 10), width=20, anchor="w").pack(side="left")
        fwpath_var = tk.StringVar(value=cfg.get("firmware_updater_path", ""))
        tk.Entry(fwrow1, textvariable=fwpath_var, relief="flat", bg="#2C2C2E",
                 font=(FONT, 9)).pack(side="left", fill="x", expand=True, ipady=3)

        def fw_browse():
            p = filedialog.askopenfilename(
                title="Epson Firmware-Updater waehlen",
                filetypes=[("Programm", "*.exe"), ("Alle", "*.*")])
            if p:
                fwpath_var.set(p)
                cfg["firmware_updater_path"] = p
                ep_save_config(cfg)
        ttk.Button(fwrow1, text="...", style="EP.Ghost.TButton",
                   command=fw_browse).pack(side="left", padx=6)

        def fw_launch():
            p = fwpath_var.get().strip()
            cfg["firmware_updater_path"] = p
            ep_save_config(cfg)
            if not p or not os.path.isfile(p):
                messagebox.showwarning("Firmware-Updater",
                                       "Bitte zuerst den Epson-Updater (z.B. "
                                       "FWCH68TL_CB04PB.exe) auswaehlen.")
                return
            if not messagebox.askyesno(
                    "Firmware-Updater starten",
                    "Jetzt Epsons offiziellen Updater starten?\n\n%s\n\n"
                    "Waehrend des Updates Geraet nicht ausschalten." % p):
                return
            try:
                if os.name == "nt":
                    os.startfile(p)  # noqa
                else:
                    import subprocess
                    subprocess.Popen([p])
                log("Firmware-Updater gestartet: %s" % p)
            except Exception as e:
                messagebox.showerror("Fehler", "Start fehlgeschlagen:\n%s" % e)

        def fw_webcfg():
            url = "%s://%s/" % (ep_scheme(cfg), state["ip"])
            webbrowser.open(url)
            log("Web Config geoeffnet (Firmware: Device Management > Firmware Update).")

        fwrow2 = tk.Frame(fwc, bg=CARD)
        fwrow2.pack(fill="x", padx=14, pady=(6, 12))
        ttk.Button(fwrow2, text="Offiziellen Updater starten", style="EP.Accent.TButton",
                   command=fw_launch).pack(side="left")
        ttk.Button(fwrow2, text="Firmware in Web Config oeffnen", style="EP.Ghost.TButton",
                   command=fw_webcfg).pack(side="left", padx=6)

        wc = card(wv, "Web Config - vollstaendige Geraetekonfiguration")
        tk.Label(wc, text="Die komplette Konfiguration (Netzwerk, Sicherheit, "
                 "E-Mail/Scan-Ziele, IPsec, Zertifikate, Zeit, Sperren) liegt in der "
                 "geraeteeigenen Web-Oberflaeche. Sie ist die einzige Stelle, an der "
                 "sich ALLE Einstellungen aendern lassen.",
                 bg=CARD, fg=TEXT, font=(FONT, 10), justify="left",
                 wraplength=700).pack(anchor="w", padx=14, pady=(0, 8))
        wrow = tk.Frame(wc, bg=CARD)
        wrow.pack(fill="x", padx=14, pady=6)

        def open_webcfg(as_admin=True):
            scheme = ep_scheme(cfg)
            url = "%s://%s/" % (scheme, state["ip"])
            pw = cfg.get("admin_password", "")
            if not (as_admin and pw):
                webbrowser.open(url)
                log("Web Config geoeffnet: %s" % url)
                return

            def go(_ok=None):
                # Passwort zusaetzlich in die Zwischenablage (Fallback, falls die
                # Firmware das Formular an die Session bindet)
                try:
                    root.clipboard_clear()
                    root.clipboard_append(pw)
                except Exception:
                    pass
                if admin.get("action"):
                    import tempfile
                    try:
                        fd, path = tempfile.mkstemp(suffix=".html", prefix="wc_admin_")
                        with os.fdopen(fd, "w", encoding="utf-8") as fh:
                            fh.write(ep_autologin_html(admin["action"], admin["fields"],
                                                       admin.get("method") or "post"))
                        webbrowser.open("file:///" + path.replace("\\", "/"))
                        log("Web Config als Admin geoeffnet (Auto-Anmeldung, Passwort auch "
                            "in der Zwischenablage).")
                        # Datei mit Passwort nach 30 s (spaetestens beim Beenden) loeschen
                        _tmp_files.append(path)
                        root.after(30000, lambda p=path: _rm_tmp(p))
                        return
                    except Exception as e:
                        log("Auto-Anmeldung im Browser nicht moeglich: %s" % e)
                page = admin.get("login_page") or url
                webbrowser.open(page)
                log("Web Config geoeffnet (%s) - Admin-Passwort liegt in der Zwischenablage "
                    "(Strg+V)." % page)
            if admin.get("action"):
                go()
            else:
                admin_login(after=go)
        ttk.Button(wrow, text="Web Config als Admin oeffnen",
                   style="EP.Accent.TButton", command=open_webcfg).pack(side="left")
        ttk.Button(wrow, text="Admin neu anmelden", style="EP.Ghost.TButton",
                   command=lambda: admin_login()).pack(side="left", padx=(8, 0))

        def copy_pw():
            pw = cfg.get("admin_password", "")
            if not pw:
                messagebox.showinfo("Passwort", "Kein Admin-Passwort gespeichert "
                                    "(Reiter Einstellungen).")
                return
            root.clipboard_clear()
            root.clipboard_append(pw)
            log("Admin-Passwort in Zwischenablage kopiert.")
        ttk.Button(wrow, text="Admin-PW kopieren", style="EP.Ghost.TButton",
                   command=copy_pw).pack(side="left", padx=8)

        # ---- v1.7.7: Protokolle & Ports freischalten (als Admin) ----
        prc = card(wv, "Protokolle & Ports (Network Security > Protocol, als Admin)")
        tk.Label(prc, text="Laedt die Protokoll-Seite der Web Config mit der Admin-Anmeldung und "
                 "zeigt alle Schalter (z.B. LPR, RAW Port 9100, IPP, WSD, Bonjour, FTP, SNMP). "
                 "'Alle aktivieren' setzt alles auf an - erst mit 'Uebernehmen' wird es in den "
                 "Drucker geschrieben. Der Drucker startet die Netzwerkdienste danach evtl. kurz neu.",
                 bg=CARD, fg=MUTED, font=(FONT, 9), justify="left", wraplength=700
                 ).pack(anchor="w", padx=14)
        proto = {"page": None, "form": None, "rows": []}
        proto_box = tk.Frame(prc, bg=CARD)
        proto_box.pack(fill="x", padx=14, pady=6)
        proto_status = tk.StringVar(value="")
        tk.Label(prc, textvariable=proto_status, bg=CARD, fg=THEME["acc"],
                 font=(FONT, 9, "bold"), justify="left", wraplength=700).pack(anchor="w", padx=14)

        def proto_render():
            for w in proto_box.winfo_children():
                w.destroy()
            proto["rows"] = []
            form = proto["form"]
            if not form:
                return
            for f in form["fields"]:
                k = f["kind"]
                if k not in ("checkbox", "select", "radio") or not f.get("name"):
                    continue
                if k == "radio" and any(r["name"] == f["name"] and r["kind"] == "radio"
                                        for r in proto["rows"]):
                    continue
                r = tk.Frame(proto_box, bg=CARD)
                r.pack(fill="x", pady=1)
                label = (f.get("label") or f["name"])[:60]
                tk.Label(r, text=label, bg=CARD, fg=TEXT, font=(FONT, 9), width=34,
                         anchor="w").pack(side="left")
                tk.Label(r, text=f["name"][:20], bg=CARD, fg=MUTED, font=(FONT, 8),
                         width=18, anchor="w").pack(side="left")
                if k == "checkbox":
                    var = tk.BooleanVar(value=bool(f.get("checked")))
                    tk.Checkbutton(r, variable=var, bg=CARD, activebackground=CARD,
                                   state=("disabled" if f.get("disabled") else "normal")
                                   ).pack(side="left")
                    proto["rows"].append({"kind": "checkbox", "name": f["name"],
                                          "value": f.get("value"), "var": var, "label": label})
                elif k == "select":
                    opts = [(o["text"] or o["value"] or "", o["value"]) for o in f["options"]]
                    cur = next((t for t, v in opts if v == f.get("value")), opts[0][0] if opts else "")
                    var = tk.StringVar(value=cur)
                    ttk.Combobox(r, textvariable=var, state="readonly", width=18,
                                 values=[t for t, _v in opts]).pack(side="left")
                    proto["rows"].append({"kind": "select", "name": f["name"], "opts": opts,
                                          "var": var, "label": label})
                else:
                    grp = [g for g in form["fields"] if g["kind"] == "radio" and g["name"] == f["name"]]
                    cur = next((g for g in grp if g.get("checked")), grp[0])
                    var = tk.StringVar(value=cur.get("value"))
                    for g in grp:
                        tk.Radiobutton(r, text=(g.get("label") or g.get("value") or "?")[:14],
                                       variable=var, value=g.get("value"), bg=CARD,
                                       activebackground=CARD, font=(FONT, 8)).pack(side="left")
                    proto["rows"].append({"kind": "radio", "name": f["name"], "grp": grp,
                                          "var": var, "label": label})
            proto_status.set("%d Einstellungen geladen von %s" % (len(proto["rows"]), proto["page"]))

        def proto_load():
            if not admin.get("ok"):
                proto_status.set("Erst als Admin anmelden ...")
                admin_login(after=lambda ok: proto_load() if ok else proto_status.set(
                    "Admin-Anmeldung fehlgeschlagen - Passwort in Einstellungen pruefen."))
                return
            sess = admin["session"]
            base = "%s://%s" % (ep_scheme(cfg), state["ip"])
            if admin.get("login_page"):
                base = admin["login_page"].split("/", 3)
                base = base[0] + "//" + base[2]
            proto_status.set("Suche Protokoll-Seite ...")

            def work():
                url, html = ep_wc_find_page(sess, base, timeout=cfg.get("timeout", 3) + 3,
                                            start=admin.get("login_page") or None)

                def apply():
                    if not url:
                        proto_status.set(html + ". Seite in der Web Config: Network Security > "
                                         "Protocol (bzw. Netzwerksicherheit > Protokoll).")
                        return
                    p = _ep_parse_full(html)
                    forms = [f for f in p.forms if any(x["kind"] in ("checkbox", "select", "radio")
                                                       for x in f["fields"])]
                    if not forms:
                        proto_status.set("Protokoll-Seite gefunden, aber kein Formular: %s" % url)
                        return
                    proto["page"], proto["form"] = url, max(forms, key=lambda f: len(f["fields"]))
                    proto_render()
                    log("Protokoll-Seite geladen: %s" % url)
                ui(apply)
            submit(work)

        def proto_enable_all():
            n = 0
            for r in proto["rows"]:
                if r["kind"] == "checkbox":
                    if not r["var"].get():
                        r["var"].set(True); n += 1
                elif r["kind"] == "select":
                    en = next((t for t, _v in r["opts"] if ep_is_enable_option(t)), None)
                    if en and r["var"].get() != en:
                        r["var"].set(en); n += 1
                else:
                    en = next((g.get("value") for g in r["grp"]
                               if ep_is_enable_option(g.get("label") or g.get("value"))), None)
                    if en and r["var"].get() != en:
                        r["var"].set(en); n += 1
            proto_status.set("%d Schalter auf 'an' gesetzt - mit 'Uebernehmen' in den Drucker "
                             "schreiben." % n if proto["rows"] else "Erst 'Protokolle laden'.")

        def proto_apply():
            if not proto["form"]:
                proto_status.set("Erst 'Protokolle laden'.")
                return
            if not messagebox.askyesno("Protokolle uebernehmen", "Geaenderte Protokoll-"
                                       "Einstellungen jetzt in den Drucker schreiben?\n\nDer "
                                       "Drucker kann die Netzwerkdienste dabei kurz neu starten."):
                return
            vals = {}
            for r in proto["rows"]:
                if r["kind"] == "checkbox":
                    vals[("cb", r["name"], r["value"])] = bool(r["var"].get())
                elif r["kind"] == "select":
                    vals[("sel", r["name"])] = next((v for t, v in r["opts"] if t == r["var"].get()),
                                                    r["var"].get())
                else:
                    vals[("radio", r["name"])] = r["var"].get()
            sess, page, form = admin["session"], proto["page"], proto["form"]
            proto_status.set("Schreibe Einstellungen ...")

            def work():
                try:
                    rr = ep_wc_submit(sess, page, form, vals, timeout=cfg.get("timeout", 3) + 8)
                    msg = "Drucker antwortet HTTP %s" % rr.status_code
                    # Epson zeigt oft eine Bestaetigungsseite mit eigenem Formular (OK/Setzen)
                    p2 = _ep_parse_full(rr.text)

                    def _is_confirm(f):
                        # v1.8.0: nur echte Bestaetigungsformulare (kein Logout/Sprache/Suche)
                        act = (f.get("action") or "").lower()
                        if any(k in act for k in ("logout", "logoff", "lang", "search", "reset",
                                                  "reboot", "initial")):
                            return False
                        if any(x["kind"] in ("checkbox", "password", "text") for x in f["fields"]):
                            return False
                        return any(x["kind"] == "submit" and any(
                            w in ("%s %s" % (x.get("value") or "", x.get("name") or "")).lower()
                            for w in ("ok", "setzen", "apply", "confirm", "uebernehm", "bestaet",
                                      "next", "weiter"))
                            for x in f["fields"])
                    conf = [f for f in p2.forms if _is_confirm(f)]
                    rr2 = None
                    if conf:
                        rr2 = ep_wc_submit(sess, rr.url, conf[0], {}, timeout=cfg.get("timeout", 3) + 8)
                        msg += ", Bestaetigung HTTP %s" % rr2.status_code
                    ok = rr.status_code < 400 and (rr2 is None or rr2.status_code < 400)
                except Exception as e:
                    ok, msg = False, "Fehler: %s" % e

                def apply():
                    proto_status.set(("Uebernommen. " if ok else "NICHT uebernommen. ") + msg +
                                     (" - pruefe Ports in 15 s ..." if ok else ""))
                    log("Protokolle uebernehmen: %s" % msg)
                    if ok:
                        root.after(15000, lambda: (refresh_all(), proto_status.set(
                            "Port-Scan neu gestartet - Ergebnis im Bereich Netzwerk / Uebersicht "
                            "(Erreichbarkeit).")))
                ui(apply)
            submit(work)

        prow = tk.Frame(prc, bg=CARD)
        prow.pack(fill="x", padx=14, pady=(4, 12))
        ttk.Button(prow, text="Protokolle laden", style="EP.Accent.TButton",
                   command=proto_load).pack(side="left")
        ttk.Button(prow, text="Alle aktivieren", style="EP.Ghost.TButton",
                   command=proto_enable_all).pack(side="left", padx=6)
        ttk.Button(prow, text="Uebernehmen", style="EP.Accent.TButton",
                   command=proto_apply).pack(side="left", padx=6)

        ref = card(wv, "Wo finde ich was (Web Config)")
        refs = [
            ("Admin-Passwort", "Product Security > Change Administrator Password"),
            ("IP / TCP-IP", "Network > Basic / TCP-IP"),
            ("Protokolle & Ports", "Network Security > Protocol"),
            ("E-Mail-Server (SMTP)", "Network > Email Server > Basic"),
            ("Scan-to-Folder / FTP", "Scan-Copy / Fax > (Ziele)"),
            ("Zeit / NTP", "Device Management > Date and Time"),
            ("Zertifikate / IPsec", "Network Security > (SSL/TLS, IPsec/IP Filtering)"),
            ("Bedienfeld-Sperre", "Device Management > Control Panel"),
        ]
        for k, val in refs:
            r = tk.Frame(ref, bg=CARD)
            r.pack(fill="x", padx=14, pady=2)
            tk.Label(r, text=k, bg=CARD, fg=PRIMARY, font=(FONT, 10, "bold"),
                     width=22, anchor="w").pack(side="left")
            tk.Label(r, text=val, bg=CARD, fg=TEXT, font=(FONT, 10),
                     anchor="w").pack(side="left")
        tk.Frame(ref, bg=CARD, height=10).pack()

        wcsess = {"s": None}

        def wc_get_session(keep):
            if not EP_HAVE_HTTP:
                return None
            if keep:
                if admin.get("ok") and admin.get("session") is not None:
                    return admin["session"]          # angemeldete Admin-Session
                if wcsess["s"] is None:
                    wcsess["s"] = _ep_requests.Session()
                return wcsess["s"]
            return None

        def wc_base():
            return "%s://%s" % (ep_scheme(cfg), state["ip"])

        consc = card(wv, "Web-Konsole (HTTP gegen Drucker)")
        tk.Label(consc, text="Sendet HTTP-Requests an die Web Config - zum Ansteuern "
                 "und zum Auslesen (Discovery) echter Endpunkte. Selbstsigniertes "
                 "Zertifikat wird akzeptiert.", bg=CARD, fg=MUTED, font=(FONT, 9),
                 justify="left", wraplength=700).pack(anchor="w", padx=14)
        crow = tk.Frame(consc, bg=CARD)
        crow.pack(fill="x", padx=14, pady=(8, 4))
        wc_method = tk.StringVar(value="GET")
        ttk.Combobox(crow, textvariable=wc_method, width=7, state="readonly",
                     values=["GET", "POST", "PUT", "DELETE"]).pack(side="left")
        wc_path = tk.StringVar(value="/")
        tk.Entry(crow, textvariable=wc_path, relief="flat", bg="#2C2C2E",
                 font=("Consolas" if os.name == "nt" else "monospace", 10)
                 ).pack(side="left", fill="x", expand=True, padx=6, ipady=3)
        wc_auth = tk.StringVar(value="Keine")
        ttk.Combobox(crow, textvariable=wc_auth, width=8, state="readonly",
                     values=["Keine", "Basic", "Digest"]).pack(side="left", padx=(0, 6))
        wc_keep = tk.IntVar(value=1)
        tk.Checkbutton(crow, text="Session", variable=wc_keep, bg=CARD,
                       activebackground=CARD, font=(FONT, 9)).pack(side="left")
        tk.Label(consc, text="Body (fuer POST, z.B. feld1=wert&feld2=wert):",
                 bg=CARD, fg=MUTED, font=(FONT, 9)).pack(anchor="w", padx=14)
        wc_body = tk.Text(consc, height=3, font=("Consolas" if os.name == "nt"
                          else "monospace", 9), bg="#2C2C2E", relief="flat", wrap="word")
        wc_body.pack(fill="x", padx=14, pady=(2, 6))
        wc_resp = tk.Text(consc, height=8, font=("Consolas" if os.name == "nt"
                          else "monospace", 9), bg="#1E2530", fg="#CBD5E1",
                          relief="flat", wrap="word", insertbackground="#CBD5E1")
        wc_resp.pack(fill="both", expand=True, padx=14, pady=(0, 8))
        widgets["wc_resp"] = wc_resp

        def wc_show(res):
            wc_resp.delete("1.0", "end")
            if "error" in res:
                wc_resp.insert("end", "FEHLER: %s\n" % res["error"])
                return
            wc_resp.insert("end", "HTTP %s %s   (%s)\n" % (
                res.get("status"), res.get("reason", ""), res.get("url", "")))
            h = res.get("headers", {})
            for key in ("Server", "WWW-Authenticate", "Set-Cookie",
                        "Content-Type", "Location"):
                if key in h:
                    wc_resp.insert("end", "%s: %s\n" % (key, h[key]))
            wc_resp.insert("end", "\n" + (res.get("body") or ""))
            wc_resp.see("1.0")

        def wc_send(method=None, path=None, body=None):
            if not EP_HAVE_HTTP:
                wc_show({"error": "Modul 'requests' fehlt (in requirements aufnehmen)."})
                return
            mth = method or wc_method.get()
            pth = path if path is not None else wc_path.get()
            bd = body if body is not None else wc_body.get("1.0", "end").strip()
            amode = {"Keine": "none", "Basic": "basic", "Digest": "digest"}[wc_auth.get()]
            sess = wc_get_session(bool(wc_keep.get()))

            def work():
                res = ep_http_request(wc_base(), mth, pth, body=bd or None,
                                      auth_mode=amode, username="",
                                      password=cfg.get("admin_password", ""),
                                      session=sess, timeout=cfg["timeout"])
                ui(lambda: wc_show(res))
                ui(lambda: log("Web-Konsole %s %s -> %s" % (
                    mth, pth, res.get("status", res.get("error", "?")))))
            submit(work)

        brow = tk.Frame(consc, bg=CARD)
        brow.pack(fill="x", padx=14, pady=(0, 12))
        ttk.Button(brow, text="Senden", style="EP.Accent.TButton",
                   command=lambda: wc_send()).pack(side="left")
        ttk.Button(brow, text="Root testen (/)", style="EP.Ghost.TButton",
                   command=lambda: wc_send("GET", "/", "")).pack(side="left", padx=6)

        pwc = card(wv, "Admin-Passwort aendern")
        tk.Label(pwc, text="ACHTUNG: Merke dir das neue Passwort. Bei Verlust hilft "
                 "nur ein Werksreset am Geraet. Neues PW: 8-20 Zeichen, alphanumerisch "
                 "+ Symbole.", bg=CARD, fg="#FF9F0A", font=(FONT, 9),
                 justify="left", wraplength=700).pack(anchor="w", padx=14, pady=(0, 4))
        tk.Label(pwc, text="Der genaue Endpunkt ist firmware-spezifisch. Trage den per "
                 "F12 (Browser -> Netzwerk) ausgelesenen Pfad + Body ein; die Felder "
                 "unten fuellen dir eine Vorlage.", bg=CARD, fg=MUTED, font=(FONT, 9),
                 justify="left", wraplength=700).pack(anchor="w", padx=14, pady=(0, 6))
        pw_cur = tk.StringVar()
        pw_new = tk.StringVar()
        pw_cfm = tk.StringVar()

        def pw_row(lbl, var, show="*"):
            r = tk.Frame(pwc, bg=CARD)
            r.pack(fill="x", padx=14, pady=3)
            tk.Label(r, text=lbl, bg=CARD, fg=MUTED, font=(FONT, 10),
                     width=20, anchor="w").pack(side="left")
            tk.Entry(r, textvariable=var, show=show, relief="flat", bg="#2C2C2E",
                     font=(FONT, 10), width=28).pack(side="left", ipady=3)
        pw_row("Aktuelles Passwort", pw_cur)
        pw_row("Neues Passwort", pw_new)
        pw_row("Neues PW bestaetigen", pw_cfm)
        pw_ep = tk.StringVar(value="/cgi-bin/...  (Pfad aus F12 einsetzen)")
        r = tk.Frame(pwc, bg=CARD)
        r.pack(fill="x", padx=14, pady=3)
        tk.Label(r, text="Endpoint-Pfad (POST)", bg=CARD, fg=MUTED, font=(FONT, 10),
                 width=20, anchor="w").pack(side="left")
        tk.Entry(r, textvariable=pw_ep, relief="flat", bg="#2C2C2E",
                 font=("Consolas" if os.name == "nt" else "monospace", 9)
                 ).pack(side="left", fill="x", expand=True, ipady=3)

        def pw_prepare():
            if pw_new.get() != pw_cfm.get():
                messagebox.showwarning("Passwort", "Neues Passwort und Bestaetigung "
                                       "stimmen nicht ueberein.")
                return
            wc_method.set("POST")
            wc_auth.set("Digest")
            wc_path.set(pw_ep.get())
            bodyt = ("Current_Password=%s&New_Password=%s&Confirm_Password=%s"
                     % (pw_cur.get(), pw_new.get(), pw_cfm.get()))
            wc_body.delete("1.0", "end")
            wc_body.insert("1.0", bodyt)
            log("Passwort-Vorlage in Web-Konsole geladen - Pfad/Feldnamen ggf. "
                "an F12-Aufzeichnung anpassen, dann 'Senden'.")

        prow = tk.Frame(pwc, bg=CARD)
        prow.pack(fill="x", padx=14, pady=(6, 12))
        ttk.Button(prow, text="Vorlage in Web-Konsole laden", style="EP.Accent.TButton",
                   command=pw_prepare).pack(side="left")
        tk.Label(prow, text="  danach oben pruefen und 'Senden'", bg=CARD, fg=MUTED,
                 font=(FONT, 9)).pack(side="left")
        tk.Frame(wv, bg=BG, height=6).pack()

        # LAYER 6 - DIAGNOSE
        f = tk.Frame(content, bg=BG); frames["diagnose"] = f
        diagv = make_scroll(f)
        walkc = card(diagv, "SNMP-Walk")
        wrow2 = tk.Frame(walkc, bg=CARD)
        wrow2.pack(fill="x", padx=14, pady=8)
        walk_var = tk.StringVar(value="1.3.6.1.2.1.43.11.1.1")
        tk.Entry(wrow2, textvariable=walk_var, relief="flat", bg="#2C2C2E",
                 font=("Consolas" if os.name == "nt" else "monospace", 10)
                 ).pack(side="left", fill="x", expand=True, ipady=4)

        def do_walk():
            base = walk_var.get().strip()
            tree.delete(*tree.get_children())

            def work():
                rows = ep_snmp_walk(state["ip"], cfg["snmp_community"], base,
                                    timeout=cfg["timeout"])

                def fill():
                    if not rows:
                        tree.insert("", "end", values=("(keine Daten / SNMP aus)", ""))
                    for oid_, val in rows:
                        tree.insert("", "end", values=(oid_, val))
                ui(fill)
            submit(work)
        ttk.Button(wrow2, text="Walk", style="EP.Accent.TButton",
                   command=do_walk).pack(side="left", padx=6)
        tree = ttk.Treeview(walkc, columns=("oid", "val"), show="headings",
                            height=8, style="EP.Treeview")
        tree.heading("oid", text="OID")
        tree.heading("val", text="Wert")
        tree.column("oid", width=340)
        tree.column("val", width=300)
        tree.pack(fill="x", padx=14, pady=(0, 12))
        logc = card(diagv, "Log")
        logbox = tk.Text(logc, height=12, font=("Consolas" if os.name == "nt"
                         else "monospace", 9), bg="#1E2530", fg="#CBD5E1",
                         relief="flat", wrap="word", insertbackground="#CBD5E1")
        logbox.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        widgets["log"] = logbox

        def log(msg):
            logbox.insert("end", time.strftime("[%H:%M:%S] ") + str(msg) + "\n")
            logbox.see("end")

        # LAYER 7 - EINSTELLUNGEN
        f = tk.Frame(content, bg=BG); frames["settings"] = f
        sv = make_scroll(f)
        sc = card(sv, "Verbindungs-Einstellungen")
        svars = {}

        def setting_row(parent, key, label, show=None, width=28):
            r = tk.Frame(parent, bg=CARD)
            r.pack(fill="x", padx=14, pady=5)
            tk.Label(r, text=label, bg=CARD, fg=MUTED, font=(FONT, 10),
                     width=22, anchor="w").pack(side="left")
            var = tk.StringVar(value=str(cfg.get(key, "")))
            tk.Entry(r, textvariable=var, relief="flat", bg="#2C2C2E",
                     font=(FONT, 10), width=width, show=show).pack(side="left", ipady=4)
            svars[key] = var
            return var
        setting_row(sc, "ip", "IP-Adresse")
        setting_row(sc, "snmp_community", "SNMP Community")
        setting_row(sc, "ipp_base_path", "IPP Base-Path")
        setting_row(sc, "webcfg_scheme", "Web Config Schema (http/https)")
        setting_row(sc, "admin_user", "Admin-Benutzer (meist leer)")
        setting_row(sc, "admin_password", "Admin-Passwort", show="*")
        setting_row(sc, "timeout", "Timeout (Sek.)", width=8)
        setting_row(sc, "ink_warn_pct", "Tinte-Warnschwelle (%)", width=8)
        modrow = tk.Frame(sc, bg=CARD)
        modrow.pack(fill="x", padx=14, pady=(8, 4))
        tk.Label(modrow, text="Module:", bg=CARD, fg=MUTED,
                 font=(FONT, 10), width=22, anchor="w").pack(side="left")
        tk.Label(modrow, text=("IPP %s   SNMP %s" % (
            "OK" if EP_HAVE_IPP else "fehlt", "OK" if EP_HAVE_SNMP else "fehlt")),
            bg=CARD, fg=(OK if (EP_HAVE_IPP and EP_HAVE_SNMP) else WARN),
            font=(FONT, 10, "bold"), anchor="w").pack(side="left")

        def save_settings():
            cfg["ip"] = ep_host(svars["ip"].get()) or EP_DEFAULT_IP
            svars["ip"].set(cfg["ip"])
            cfg["snmp_community"] = svars["snmp_community"].get().strip() or "public"
            cfg["ipp_base_path"] = svars["ipp_base_path"].get().strip() or "/ipp/print"
            cfg["webcfg_scheme"] = ep_scheme({"webcfg_scheme": svars["webcfg_scheme"].get()})
            svars["webcfg_scheme"].set(cfg["webcfg_scheme"])
            cfg["admin_password"] = svars["admin_password"].get()
            cfg["admin_user"] = svars["admin_user"].get().strip()
            try:
                cfg["timeout"] = max(1, int(svars["timeout"].get()))
            except Exception:
                cfg["timeout"] = 3
            try:
                cfg["ink_warn_pct"] = max(0, min(100, int(svars["ink_warn_pct"].get())))
            except Exception:
                cfg["ink_warn_pct"] = 15
            ip_changed = (cfg["ip"] != state["ip"])
            ip_var.set(cfg["ip"])
            if ip_changed:
                _addr_reload()            # v1.11.0: neue IP sofort verwenden
            ok = ep_save_config(cfg)
            log("Einstellungen gespeichert." if ok else "Speichern fehlgeschlagen!")
            messagebox.showinfo("Einstellungen",
                                "Gespeichert.\n%s" % ep_config_path() if ok
                                else "Speichern fehlgeschlagen.")
        ttk.Button(sc, text="Speichern", style="EP.Accent.TButton",
                   command=save_settings).pack(anchor="e", padx=14, pady=(4, 14))
        scl = card(sv, "Scan-Einstellungen")
        tk.Label(scl, text="Alle Scan-Einstellungen (Quelle, Farbe, Aufloesung, Format, Groesse, "
                 "Bildregler, Leerseiten, Ablage) und die Scan-Einstellungen im Geraet (Web "
                 "Config) liegen auf der Seite 'Scan-Einstellungen'.", bg=CARD, fg=MUTED,
                 font=(FONT, 9), justify="left", wraplength=700).pack(anchor="w", padx=14)
        ttk.Button(scl, text="Scan-Einstellungen oeffnen", style="EP.Ghost.TButton",
                   command=lambda: show("scannen")).pack(anchor="w", padx=14, pady=(4, 12))
        pathcard = card(sv, "Ablage")
        tk.Label(pathcard, text=ep_config_path(), bg=CARD, fg=MUTED,
                 font=(FONT, 9), justify="left", wraplength=700
                 ).pack(anchor="w", padx=14, pady=(0, 12))

        # REFRESH-LOGIK
        def set_pill(connected):
            state["connected"] = connected
            if connected:
                pill.configure(text="  verbunden  ", bg="#234A33", fg="#B9F2CE")
            else:
                pill.configure(text="  nicht erreichbar  ", bg="#5A2E33", fg="#FFD7D7")

        def render_reach(results):
            for w in reach_holder.winfo_children():
                w.destroy()
            for w in widgets["port_holder"].winfo_children():
                w.destroy()
            any_open = False
            for port, label, is_open in results:
                if is_open:
                    any_open = True
                for holder in (reach_holder, widgets["port_holder"]):
                    r = tk.Frame(holder, bg=CARD)
                    r.pack(fill="x", pady=2)
                    tk.Label(r, text="  ", bg=(OK if is_open else "#32485e")).pack(side="left", padx=(0, 8))
                    tk.Label(r, text="%d" % port, bg=CARD, fg=TEXT,
                             font=(FONT, 10, "bold"), width=6, anchor="w").pack(side="left")
                    tk.Label(r, text=label, bg=CARD, fg=MUTED,
                             font=(FONT, 10), width=22, anchor="w").pack(side="left")
                    tk.Label(r, text=("offen" if is_open else "zu / gefiltert"),
                             bg=CARD, fg=(OK if is_open else MUTED),
                             font=(FONT, 10)).pack(side="left")
            set_pill(any_open)

        def render_ink(markers, holders):
            for holder in holders:
                for w in holder.winfo_children():
                    w.destroy()
            if not markers:
                for holder in holders:
                    tk.Label(holder, text="Keine Tintendaten (IPP/SNMP).",
                             bg=CARD, fg=MUTED, font=(FONT, 10)).pack(anchor="w", padx=14, pady=8)
                return
            try:
                warn_pct = int(cfg.get("ink_warn_pct", 15))
            except Exception:
                warn_pct = 15
            low_names = []
            for holder in holders:
                for m in markers:
                    bar = InkBar(holder)
                    bar.pack(fill="x", pady=3)
                    pct = m.get("pct")
                    low = pct is not None and pct <= warn_pct
                    color = THEME["bad"] if low else ep_color_for(m.get("color") or m.get("name"))
                    bar.set(m["name"] or "Supply", pct, color)
                    if low:
                        low_names.append("%s (%d%%)" % (m["name"] or "Supply", pct))
            if low_names:
                # nur einmal pro tatsaechlicher Aenderung loggen, kein Spam bei jedem Poll
                key = tuple(sorted(low_names))
                if state.get("_last_ink_warn") != key:
                    state["_last_ink_warn"] = key
                    log("WARNUNG: Tinte niedrig (<= %d%%): %s" % (warn_pct, ", ".join(low_names)))
            else:
                state["_last_ink_warn"] = None

        def refresh_all():
            state["ip"] = ep_host(ip_var.get()) or EP_DEFAULT_IP
            if ip_var.get().strip() != state["ip"]:
                ip_var.set(state["ip"])
            if "ip" in svars and svars["ip"].get().strip() != state["ip"]:
                svars["ip"].set(state["ip"])        # v1.9.3: Einstellungen-Feld synchron
            state["ipp_ink"] = False
            log("Aktualisiere %s ..." % state["ip"])
            for _k in v:
                v[_k].set("-")

            def set_if(var, value):
                if value in (None, "", "None", "-"):
                    return
                var.set(str(value))

            def is_empty(var):
                return var.get() in ("", "-")

            def work_ports():
                results = []
                for port, label in EP_SCAN_PORTS:
                    results.append((port, label,
                                    ep_tcp_open(state["ip"], port, timeout=cfg["timeout"])))
                ui(lambda: render_reach(results))
            submit(work_ports)

            def work_ipp():
                data = ep_ipp_query(state["ip"], base_path=cfg["ipp_base_path"],
                                    tls=cfg["ipp_tls"])

                def fill():
                    if "error" in data:
                        log("IPP: %s" % data["error"])
                        return
                    set_if(v["name"], data.get("name"))
                    set_if(v["model"], data.get("model") or data.get("manufacturer"))
                    set_if(v["serial"], data.get("serial"))
                    set_if(v["firmware"], data.get("firmware"))
                    if data.get("firmware"):
                        widgets["fw_var"].set(str(data.get("firmware")))
                    elif widgets["fw_var"].get() in ("", "-"):
                        widgets["fw_var"].set("n/a (per Web Config ablesbar)")
                    st = (str(data.get("state") or "") + "  "
                          + (data.get("state_msg") or "")).strip()
                    set_if(v["state"], st)
                    if data.get("uptime"):
                        set_if(v["uptime"], ep_fmt_uptime(data.get("uptime")))
                    markers = data.get("markers") or []
                    if markers:
                        state["ipp_ink"] = True
                        render_ink(markers, [widgets["ink_holder"], widgets["ink_ov_holder"]])
                    log("IPP OK via %s (TLS=%s, %d Marker%s)." % (
                        data.get("path", "?"), "an" if data.get("tls") else "aus",
                        len(markers), "" if data.get("serial") else ", Serie leer -> SNMP"))
                ui(fill)
            submit(work_ipp)

            def work_snmp():
                got = ep_snmp_get(state["ip"], cfg["snmp_community"], EP_OID,
                                  timeout=cfg["timeout"])

                def fill():
                    if "__error__" in got:
                        log("SNMP: %s" % got["__error__"])
                        return
                    set_if(v["pages"], got.get("lifeCount"))
                    nvv["ip"].set(state["ip"])
                    set_if(nvv["sysname"], got.get("sysName"))
                    set_if(nvv["descr"], got.get("sysDescr"))
                    if is_empty(v["serial"]):
                        set_if(v["serial"], got.get("prtSerial"))
                    if is_empty(v["name"]):
                        set_if(v["name"], got.get("prtName") or got.get("sysName")
                               or got.get("sysDescr"))
                    if is_empty(v["model"]):
                        set_if(v["model"], got.get("prtName") or got.get("sysDescr"))
                    if is_empty(v["state"]):
                        set_if(v["state"], _ep_snmp_status_text(
                            got.get("hrPrinterStatus"), got.get("hrPrinterError")))
                    log("SNMP OK.")
                ui(fill)
                # v1.7.1: KEIN Tk-Zugriff im Worker-Thread (vorher winfo_children()
                # hier -> "main thread is not in main loop"). Nur Flag lesen,
                # Pruefung auf vorhandene Balken im Main-Thread.
                if not state.get("ipp_ink"):
                    sink = ep_snmp_ink(state["ip"], cfg["snmp_community"],
                                       timeout=cfg["timeout"])
                    if sink:
                        markers = [{"name": m["name"], "color": m["name"],
                                    "pct": m["pct"]} for m in sink]

                        def fill_ink(markers=markers):
                            # v1.8.0: im Main-Thread pruefen, ob IPP schon Balken lieferte
                            if not state.get("ipp_ink"):
                                render_ink(markers, [widgets["ink_holder"],
                                                     widgets["ink_ov_holder"]])
                        ui(fill_ink)
            submit(work_snmp)
            # v1.7.7: automatisch als Admin anmelden (Web Config + IPP)
            if cfg.get("admin_password", ""):
                root.after(800, admin_login)

        self._refresh_all = refresh_all
        show("uebersicht")
        nvv["ip"].set(state["ip"])
        log("%s v%s gestartet. IPP=%s SNMP=%s" % (
            EP_APP_TITLE, EP_VERSION, EP_HAVE_IPP, EP_HAVE_SNMP))
        if not EP_HAVE_IPP:
            log("Hinweis: 'pyipp' fehlt -> Status/Tinte via IPP deaktiviert.")
        if not EP_HAVE_SNMP:
            log("Hinweis: 'pysnmp' fehlt -> SNMP-Funktionen deaktiviert.")

        def _save_state():
            try:
                cfg["ip"] = ep_host(ip_var.get()) or EP_DEFAULT_IP
                if "ink_warn_pct" in svars:
                    try:
                        cfg["ink_warn_pct"] = max(0, min(100, int(svars["ink_warn_pct"].get())))
                    except Exception:
                        pass
                if "snmp_community" in svars:
                    cfg["snmp_community"] = svars["snmp_community"].get().strip() or "public"
                if "ipp_base_path" in svars:
                    cfg["ipp_base_path"] = svars["ipp_base_path"].get().strip() or "/ipp/print"
                if "webcfg_scheme" in svars:
                    cfg["webcfg_scheme"] = ep_scheme({"webcfg_scheme": svars["webcfg_scheme"].get()})
                if "admin_password" in svars:
                    cfg["admin_password"] = svars["admin_password"].get()
                if "admin_user" in svars:
                    cfg["admin_user"] = svars["admin_user"].get().strip()
                if "timeout" in svars:
                    try:
                        cfg["timeout"] = max(1, int(svars["timeout"].get()))
                    except Exception:
                        pass
                cfg["firmware_updater_path"] = fwpath_var.get().strip()
                ep_save_config(cfg)
            except Exception:
                pass
            for pth in list(_tmp_files):          # Auto-Login-Dateien entfernen
                _rm_tmp(pth)
        self.save_state = _save_state

        # v1.11.0: neue IP sofort uebernehmen
        def _addr_reload():
            new = ep_host(ip_var.get()) or EP_DEFAULT_IP
            if new != state["ip"]:
                admin["session"] = None          # Admin-Sitzung gehoerte zur alten IP
                set_admin_pill(False, "")
                log("IP geaendert: %s -> %s" % (state["ip"], new))
            cfg["ip"] = new
            ep_save_config(cfg)
            aw.sync()
            refresh_all()
            studio_toast("Drucker: lade %s ..." % new)
            studio_recheck(self, 2000)
        aw = watch_addr(self, [ip_entry], _addr_reload, name="Drucker")
        self.addr_reload = _addr_reload
        self.status_targets = lambda: [(ep_host(ip_var.get()) or EP_DEFAULT_IP, 80)]

        poll()


# ============================================================================
# ============================================================================
#  MODUL 6  -  SWITCH  Cisco managed (SNMP Port-Uebersicht + Management)
#             (portiert aus Q-SYS Plugin Cisco_SG350_Port_Overview v1.3.0)
# ============================================================================
# ============================================================================
# SNMP SET (fuer Management-Modus) - eigener Import, weich.
SW_HAVE_SET = False
SW_SET_MODE = None
try:
    from pysnmp.hlapi.v3arch.asyncio import set_cmd as _snmp_set_cmd  # type: ignore
    from pysnmp.proto.rfc1902 import Integer as _SNMP_Integer  # type: ignore
    SW_SET_MODE = "async7"
    SW_HAVE_SET = True
except Exception:
    try:
        from pysnmp.hlapi import setCmd as _snmp_set_cmd  # type: ignore
        from pysnmp.proto.rfc1902 import Integer as _SNMP_Integer  # type: ignore
        SW_SET_MODE = "sync4"
        SW_HAVE_SET = True
    except Exception:
        SW_HAVE_SET = False

# Verfuegbarkeit von openpyxl (Excel-Export) pruefen, ohne es zu laden
try:
    import importlib.util as _ilu
    SW_HAVE_XLSX = _ilu.find_spec("openpyxl") is not None
except Exception:
    SW_HAVE_XLSX = False


def _downloads_dir():
    """Ziel-Ordner fuer Exporte: fest C:\\Downloads (wird angelegt).
    Nicht-Windows/Fehler -> ~/Downloads bzw. Home als Fallback."""
    if os.name == "nt":
        d = "C:\\Downloads"
        try:
            os.makedirs(d, exist_ok=True)
            return d
        except Exception:
            pass
    home = os.path.expanduser("~")
    d = os.path.join(home, "Downloads")
    try:
        os.makedirs(d, exist_ok=True)
        return d
    except Exception:
        return home


SW_OID = {
    "ifAdminStatus":  "1.3.6.1.2.1.2.2.1.7",
    "ifOperStatus":   "1.3.6.1.2.1.2.2.1.8",
    "ifSpeed":        "1.3.6.1.2.1.2.2.1.5",
    "ifAlias":        "1.3.6.1.2.1.31.1.1.1.18",
    "poeAdminEnable": "1.3.6.1.2.1.105.1.1.1.3",
    "poeDetectStatus": "1.3.6.1.2.1.105.1.1.1.6",
    "sysName":        "1.3.6.1.2.1.1.5.0",
    "arp":            "1.3.6.1.2.1.4.22.1.2",
    "fdb":            "1.3.6.1.2.1.17.4.3.1.2",
    "bpif":           "1.3.6.1.2.1.17.1.4.1.2",
    # v1.7.0: Q-BRIDGE-MIB Port-VLAN (PVID, Index = dot1dBasePort)
    "pvid":           "1.3.6.1.2.1.17.7.1.4.5.1.1",
    # v1.7.0: LLDP-MIB Remote-Tabelle (Index = timeMark.localPort.remIndex)
    "lldpRemPortId":   "1.0.8802.1.1.2.1.4.1.1.7",
    "lldpRemPortDesc": "1.0.8802.1.1.2.1.4.1.1.8",
    "lldpRemSysName":  "1.0.8802.1.1.2.1.4.1.1.9",
}

# Modell -> (Ports gesamt = ifIndex 1..N, PoE-Ports). "Custom" nutzt manuelle Felder.
SW_MODEL_LIST = [
    ("Custom (manuell)", 0, 0),
    ("SG250-08", 8, 0), ("SG250-08HP", 8, 8), ("SG250-10P", 10, 8),
    ("SG250-18", 18, 0), ("SG250-26", 26, 0), ("SG250-26P", 26, 24),
    ("SG250-26HP", 26, 24), ("SG250-50", 50, 0), ("SG250-50P", 50, 48),
    ("SG250-50HP", 50, 48),
    ("SG350-10", 10, 0), ("SG350-10P", 10, 8), ("SG350-10MP", 10, 8),
    ("SG350-28", 28, 0), ("SG350-28P", 28, 24), ("SG350-28MP", 28, 24),
    ("SG350-52", 52, 0), ("SG350-52P", 52, 48), ("SG350-52MP", 52, 48),
    ("SG350X-24", 28, 0), ("SG350X-24P", 28, 24), ("SG350X-24MP", 28, 24),
    ("SG350X-48", 52, 0), ("SG350X-48P", 52, 48), ("SG350X-48MP", 52, 48),
    ("SG550X-24", 28, 0), ("SG550X-24P", 28, 24), ("SG550X-24MP", 28, 24),
    ("SG550X-48", 52, 0), ("SG550X-48P", 52, 48), ("SG550X-48MP", 52, 48),
    ("CBS250-8T", 8, 0), ("CBS250-8PP-D", 8, 8), ("CBS250-8P-E-2G", 10, 8),
    ("CBS250-8FP-E-2G", 10, 8), ("CBS250-16T-2G", 18, 0), ("CBS250-16P-2G", 18, 16),
    ("CBS250-24T-4G", 28, 0), ("CBS250-24P-4G", 28, 24), ("CBS250-24FP-4G", 28, 24),
    ("CBS250-24T-4X", 28, 0), ("CBS250-24P-4X", 28, 24), ("CBS250-24FP-4X", 28, 24),
    ("CBS250-48T-4G", 52, 0), ("CBS250-48P-4G", 52, 48), ("CBS250-48PP-4G", 52, 48),
    ("CBS250-48T-4X", 52, 0), ("CBS250-48P-4X", 52, 48),
    ("CBS350-8T-E-2G", 10, 0), ("CBS350-8P-E-2G", 10, 8), ("CBS350-8FP-E-2G", 10, 8),
    ("CBS350-8P-2G", 10, 8), ("CBS350-8MP-2X", 10, 8), ("CBS350-16T-2G", 18, 0),
    ("CBS350-16P-2G", 18, 16), ("CBS350-16FP-2G", 18, 16), ("CBS350-24T-4G", 28, 0),
    ("CBS350-24P-4G", 28, 24), ("CBS350-24FP-4G", 28, 24), ("CBS350-24S-4G", 28, 0),
    ("CBS350-24T-4X", 28, 0), ("CBS350-24P-4X", 28, 24), ("CBS350-24FP-4X", 28, 24),
    ("CBS350-48T-4G", 52, 0), ("CBS350-48P-4G", 52, 48), ("CBS350-48FP-4G", 52, 48),
    ("CBS350-48T-4X", 52, 0), ("CBS350-48P-4X", 52, 48), ("CBS350-48FP-4X", 52, 48),
    ("SF350-08", 8, 0), ("SF352-08", 10, 0), ("SF352-08P", 10, 8),
    ("SF352-08MP", 10, 8), ("SF350-24", 28, 0), ("SF350-24P", 28, 24),
    ("SF350-24MP", 28, 24), ("SF350-48", 52, 0), ("SF350-48P", 52, 48),
    ("SF350-48MP", 52, 48),
    ("SF550X-24", 28, 0), ("SF550X-24P", 28, 24), ("SF550X-24MP", 28, 24),
    ("SF550X-48", 52, 0), ("SF550X-48P", 52, 48), ("SF550X-48MP", 52, 48),
]
SW_MODELS = {m[0]: (m[1], m[2]) for m in SW_MODEL_LIST}


def _sw_octets(val):
    try:
        return bytes(val.asOctets())
    except Exception:
        return None


def sw_snmp_walk(ip, community, base_oid, timeout=3):
    """Walk einer OID-Spalte. Liste (oid_str, pretty, raw_bytes|None)."""
    if not EP_HAVE_SNMP:
        return []

    async def _a():
        rows = []
        tgt = await _Udp.create((ip, 161), timeout=timeout, retries=0)
        async for (ei, es, ex, vbs) in _snmp_walk_cmd(
                _Eng(), _Comm(community, mpModel=1), tgt, _Ctx(),
                _OT(_OID(base_oid)), lexicographicMode=False):
            if ei or es:
                break
            for vb in vbs:
                rows.append((str(vb[0]), vb[1].prettyPrint(), _sw_octets(vb[1])))
        return rows
    try:
        if EP_SNMP_MODE == "async7":
            return ep_run_async(_a())
        rows = []
        it = _snmp_walk_cmd(_Eng(), _Comm(community, mpModel=1),
                            _Udp((ip, 161), timeout=timeout, retries=0),
                            _Ctx(), _OT(_OID(base_oid)), lexicographicMode=False)
        for (ei, es, ex, vbs) in it:
            if ei or es:
                break
            for vb in vbs:
                rows.append((str(vb[0]), vb[1].prettyPrint(), _sw_octets(vb[1])))
        return rows
    except Exception:
        return []


def sw_snmp_set(ip, community, oid, ival, timeout=3, unsigned=False):
    """SNMP SET einer INTEGER- (bzw. Unsigned32-) Variable. Wirft bei Fehler."""
    if not SW_HAVE_SET:
        raise RuntimeError("pysnmp SET nicht verfuegbar")
    _typ = _SNMP_Integer
    if unsigned:
        # v1.8.0: dot1qPvid ist VlanIndex = Unsigned32
        try:
            from pysnmp.proto.rfc1902 import Unsigned32 as _typ  # type: ignore
        except Exception:
            _typ = _SNMP_Integer

    async def _a():
        tgt = await _Udp.create((ip, 161), timeout=timeout, retries=0)
        ei, es, ex, vbs = await _snmp_set_cmd(
            _Eng(), _Comm(community, mpModel=1), tgt, _Ctx(),
            _OT(_OID(oid), _typ(ival)))
        if ei:
            raise RuntimeError(str(ei))
        if es:
            raise RuntimeError(es.prettyPrint())
    if SW_SET_MODE == "async7":
        ep_run_async(_a())
        return
    it = _snmp_set_cmd(_Eng(), _Comm(community, mpModel=1),
                       _Udp((ip, 161), timeout=timeout, retries=0),
                       _Ctx(), _OT(_OID(oid), _typ(ival)))
    ei, es, ex, vbs = next(it)
    if ei:
        raise RuntimeError(str(ei))
    if es:
        raise RuntimeError(es.prettyPrint())


def sw_speed_str(bps):
    try:
        bps = int(bps)
    except Exception:
        return ""
    if bps >= 1000000000:
        return "1 Gbit"
    if bps >= 100000000:
        return "100 Mbit"
    if bps >= 10000000:
        return "10 Mbit"
    return ""


def sw_config_path():
    return os.path.join(_base_dir(), "switch_config.json")


def sw_load_config():
    try:
        with open(sw_config_path(), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def sw_save_config(cfg):
    try:
        with open(sw_config_path(), "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


class SwitchModule(ttk.Frame):
    """Layer: Cisco managed Switch (SNMP Port-Uebersicht + Management-Modus)."""

    def __init__(self, parent):
        super().__init__(parent)
        self.cfg = sw_load_config()
        self.ui_q = queue.Queue()
        self.port_count = 28
        self.poe_ports = 24
        self.ports = {}          # idx -> dict(admin,oper,speed,poe,ip,desc)
        self.cells = {}          # (col, idx) -> StringVar
        self.toggles = {}        # (kind, idx) -> (BooleanVar, Checkbutton)
        self._sync_lock = False
        self._poll_running = False
        self._auto_after = None
        self._build()
        self._apply_model()
        self._build_table()
        self._pump()
        # Auto-Poll starten, falls Intervall > 0
        self._schedule_auto()

    # ---- UI-Queue ----
    def _pump(self):
        # Robust: ein fehlerhafter Callback darf die UI-Queue nicht beenden
        # (sonst friert der Layer still ein).
        while True:
            try:
                fn = self.ui_q.get_nowait()
            except queue.Empty:
                break
            try:
                fn()
            except Exception as exc:
                print("[UI] Callback-Fehler in %s: %s" % (type(self).__name__, exc))
        self.after(60, self._pump)

    def ui(self, fn):
        self.ui_q.put(fn)

    def submit(self, fn):
        threading.Thread(target=fn, daemon=True).start()

    # ---- Aufbau Kopf ----
    def _build(self):
        top = ttk.LabelFrame(self, text="Verbindung")
        top.pack(fill="x", padx=8, pady=6)
        ttk.Label(top, text="Modell").grid(row=0, column=0, sticky="e", padx=4, pady=3)
        self.model_var = tk.StringVar(value=self.cfg.get("model", "SG350-28P"))
        self.cmb_model = ttk.Combobox(top, textvariable=self.model_var, width=18,
                                      state="readonly",
                                      values=[m[0] for m in SW_MODEL_LIST])
        self.cmb_model.grid(row=0, column=1, padx=4, pady=3, sticky="w")
        self.cmb_model.bind("<<ComboboxSelected>>", lambda e: self._on_model_change())

        ttk.Label(top, text="IP-Adresse").grid(row=0, column=2, sticky="e", padx=4)
        self.ip_var = tk.StringVar(value=self.cfg.get("ip", "192.168.1.254"))
        e_ip = ttk.Entry(top, textvariable=self.ip_var, width=16)
        e_ip.grid(row=0, column=3, padx=4, pady=3)

        ttk.Label(top, text="SNMP Community").grid(row=1, column=0, sticky="e", padx=4)
        self.comm_var = tk.StringVar(value=self.cfg.get("community", "public"))
        e_comm = ttk.Entry(top, textvariable=self.comm_var, width=16)
        e_comm.grid(row=1, column=1, padx=4, pady=3, sticky="w")
        self._aw = watch_addr(self, [e_ip], self.addr_reload, [e_comm], name="Switch")

        ttk.Label(top, text="Poll-Intervall (s)").grid(row=1, column=2, sticky="e", padx=4)
        self.poll_var = tk.StringVar(value=str(self.cfg.get("poll_interval", 30)))
        ttk.Entry(top, textvariable=self.poll_var, width=8).grid(row=1, column=3, padx=4, pady=3, sticky="w")

        # Custom-Felder
        ttk.Label(top, text="Port Count").grid(row=2, column=0, sticky="e", padx=4)
        self.pc_var = tk.StringVar(value=str(self.cfg.get("port_count", 28)))
        self.e_pc = ttk.Entry(top, textvariable=self.pc_var, width=8)
        self.e_pc.grid(row=2, column=1, padx=4, pady=3, sticky="w")
        ttk.Label(top, text="PoE Ports").grid(row=2, column=2, sticky="e", padx=4)
        self.poe_var = tk.StringVar(value=str(self.cfg.get("poe_ports", 24)))
        self.e_poe = ttk.Entry(top, textvariable=self.poe_var, width=8)
        self.e_poe.grid(row=2, column=3, padx=4, pady=3, sticky="w")

        # Management
        self.mng_var = tk.BooleanVar(value=bool(self.cfg.get("management", False)))
        ttk.Checkbutton(top, text="Management (SNMP SET)", variable=self.mng_var,
                        command=self._on_mng_change).grid(row=3, column=0, columnspan=2,
                                                          sticky="w", padx=4, pady=3)
        ttk.Label(top, text="Write Community").grid(row=3, column=2, sticky="e", padx=4)
        self.wcomm_var = tk.StringVar(value=self.cfg.get("write_community", "private"))
        self.e_wcomm = ttk.Entry(top, textvariable=self.wcomm_var, width=16, show="*")
        self.e_wcomm.grid(row=3, column=3, padx=4, pady=3, sticky="w")

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=8, pady=(0, 4))
        ttk.Button(bar, text="Verbinden / Poll jetzt", command=self.do_poll).pack(side="left", padx=4)
        ttk.Button(bar, text="Excel-Export", command=self.export_excel).pack(side="left", padx=4)
        ttk.Button(bar, text="LLDP-Nachbarn", command=self.show_lldp).pack(side="left", padx=4)
        self.status_var = tk.StringVar(value="Bereit")
        ttk.Label(bar, textvariable=self.status_var, foreground="#0A84FF").pack(side="left", padx=10)

        summ = ttk.Frame(self)
        summ.pack(fill="x", padx=8, pady=(0, 4))
        self.sum_up = tk.StringVar(value="-")
        self.sum_poe = tk.StringVar(value="-")
        self.sum_dis = tk.StringVar(value="-")
        for lab, var in (("Aktiv:", self.sum_up), ("PoE aktiv:", self.sum_poe),
                         ("Gesperrt:", self.sum_dis)):
            ttk.Label(summ, text=lab).pack(side="left", padx=(8, 2))
            ttk.Label(summ, textvariable=var, width=5,
                      foreground="#0A84FF").pack(side="left")

        # Tabellen-Container (scrollbar)
        outer = ttk.LabelFrame(self, text="Ports")
        outer.pack(fill="both", expand=True, padx=8, pady=6)
        self.canvas = tk.Canvas(outer, highlightthickness=0)
        vbar = ttk.Scrollbar(outer, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vbar.set)
        vbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.tblf = ttk.Frame(self.canvas)
        self._win = self.canvas.create_window((0, 0), window=self.tblf, anchor="nw")
        self.tblf.bind("<Configure>",
                       lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self._win, width=e.width))

        self._rectify()

    def _rectify(self):
        custom = (self.model_var.get() == "Custom (manuell)")
        st = "normal" if custom else "disabled"
        self.e_pc.config(state=st)
        self.e_poe.config(state=st)
        mng = self.mng_var.get()
        self.e_wcomm.config(state="normal" if mng else "disabled")

    def _apply_model(self):
        pc, poe = SW_MODELS.get(self.model_var.get(), (0, 0))
        if pc > 0:
            self.port_count, self.poe_ports = pc, poe
        else:
            try:
                self.port_count = max(1, int(self.pc_var.get()))
            except Exception:
                self.port_count = 28
            try:
                self.poe_ports = max(0, int(self.poe_var.get()))
            except Exception:
                self.poe_ports = 0
        self.ports = {i: dict(admin=2, oper=2, speed=0, poe=2, ip="", mac="", desc="", vlan="")
                      for i in range(1, self.port_count + 1)}
        self.bp_of_if = {}   # ifIndex -> dot1dBasePort (fuer PVID-SET)

    def _on_model_change(self):
        self._rectify()
        self._apply_model()
        self._build_table()

    def _on_mng_change(self):
        self._rectify()
        self._build_table()

    # ---- Tabelle aufbauen ----
    def _build_table(self):
        for w in self.tblf.winfo_children():
            w.destroy()
        self.cells.clear()
        self.toggles.clear()
        mng = self.mng_var.get()
        cols = [("Port", 5)]
        cols.append(("Admin", 8))
        if mng:
            cols.append(("Set", 5))
        cols += [("Link", 9), ("Speed", 9), ("PoE", 6)]
        if mng:
            cols.append(("Set", 5))
        cols.append(("VLAN", 6))
        if mng:
            cols.append(("PVID setzen", 12))
        cols += [("IP-Adresse", 18), ("MAC-Adressen", 34), ("Beschreibung", 20)]
        for c, (lab, w) in enumerate(cols):
            ttk.Label(self.tblf, text=lab, font=("Segoe UI", 9, "bold"),
                      width=w, anchor="w").grid(row=0, column=c, padx=2, pady=2, sticky="w")

        for i in range(1, self.port_count + 1):
            r = i
            col = 0
            ttk.Label(self.tblf, text=str(i), width=5).grid(row=r, column=col, padx=2, sticky="w"); col += 1
            for key, w in (("admin", 8),):
                var = tk.StringVar(value="-")
                self.cells[(key, i)] = var
                ttk.Label(self.tblf, textvariable=var, width=w).grid(row=r, column=col, padx=2, sticky="w"); col += 1
            if mng:
                bv = tk.BooleanVar(value=False)
                cb = ttk.Checkbutton(self.tblf, variable=bv,
                                     command=lambda p=i: self._toggle_admin(p))
                cb.grid(row=r, column=col, padx=2); col += 1
                self.toggles[("admin", i)] = (bv, cb)
            for key, w in (("link", 9), ("speed", 9), ("poe", 6)):
                var = tk.StringVar(value="-")
                self.cells[(key, i)] = var
                ttk.Label(self.tblf, textvariable=var, width=w).grid(row=r, column=col, padx=2, sticky="w"); col += 1
            if mng:
                bv = tk.BooleanVar(value=False)
                cb = ttk.Checkbutton(self.tblf, variable=bv,
                                     command=lambda p=i: self._toggle_poe(p))
                cb.grid(row=r, column=col, padx=2); col += 1
                self.toggles[("poe", i)] = (bv, cb)
            var = tk.StringVar(value="-")
            self.cells[("vlan", i)] = var
            ttk.Label(self.tblf, textvariable=var, width=6).grid(row=r, column=col, padx=2, sticky="w"); col += 1
            if mng:
                vf = ttk.Frame(self.tblf)
                vf.grid(row=r, column=col, padx=2, sticky="w"); col += 1
                ev = tk.StringVar(value="")
                ttk.Entry(vf, textvariable=ev, width=5).pack(side="left")
                ttk.Button(vf, text="Set", width=4,
                           command=lambda p=i, v=ev: self._set_pvid(p, v)).pack(side="left", padx=(2, 0))
            for key, w in (("ip", 18), ("mac", 34), ("desc", 20)):
                var = tk.StringVar(value="")
                self.cells[(key, i)] = var
                ttk.Label(self.tblf, textvariable=var, width=w, anchor="w").grid(row=r, column=col, padx=2, sticky="w"); col += 1
        # bestehende Daten wieder anzeigen
        for i in range(1, self.port_count + 1):
            self._show_port(i)

    def _cell(self, key, i, val):
        var = self.cells.get((key, i))
        if var is not None:
            var.set(val)

    def _show_port(self, p):
        d = self.ports.get(p)
        if not d:
            return
        self._cell("admin", p, "UP" if d["admin"] == 1 else "DOWN")
        self._cell("link", p, "DISABLED" if d["admin"] != 1
                   else ("UP" if d["oper"] == 1 else "DOWN"))
        self._cell("speed", p, sw_speed_str(d["speed"]) if d["oper"] == 1 else "")
        self._cell("poe", p, "n/a" if p > self.poe_ports
                   else ("EIN" if d["poe"] == 1 else "AUS"))
        self._cell("ip", p, d["ip"])
        self._cell("mac", p, d.get("mac", ""))
        self._cell("desc", p, d["desc"])
        self._cell("vlan", p, str(d.get("vlan", "")) or "-")
        # Management-Toggles an Ist-Zustand angleichen (ohne SET)
        self._sync_lock = True
        t = self.toggles.get(("admin", p))
        if t:
            t[0].set(d["admin"] == 1)
        t = self.toggles.get(("poe", p))
        if t:
            is_poe = (p <= self.poe_ports)
            t[0].set(d["poe"] == 1)
            t[1].config(state="normal" if is_poe else "disabled")
        self._sync_lock = False

    def _update_summary(self):
        up = sum(1 for p in self.ports.values() if p["oper"] == 1)
        poe_n = sum(1 for p in self.ports.values() if p["poe"] == 1)
        dis = sum(1 for p in self.ports.values() if p["admin"] != 1)
        self.sum_up.set(str(up))
        self.sum_poe.set(str(poe_n))
        self.sum_dis.set(str(dis))

    # ---- Poll ----
    # v1.11.0: neue Adresse sofort uebernehmen und neu abfragen
    def addr_reload(self):
        ip = addr_clean(self.ip_var.get())
        if ip != self.ip_var.get().strip():
            self.ip_var.set(ip)
        self.save_state()
        studio_recheck(self, 1200)
        if not ip:
            return
        if not EP_HAVE_SNMP:
            studio_toast("Switch: Adresse gespeichert (Bibliothek fehlt)", "warn")
            return
        if not (True):
            studio_toast("Switch: Adresse gespeichert - Zugangsdaten fehlen", "warn")
            return
        studio_toast("Switch: lade %s ..." % ip)
        when_idle(self, self.do_poll)

    def status_targets(self):
        ip = addr_clean(self.ip_var.get())
        return [(ip, None)] if ip else []

    def do_poll(self):
        if self._poll_running:
            return
        if not EP_HAVE_SNMP:
            messagebox.showwarning(APP_NAME, "pysnmp ist nicht installiert - "
                                   "Switch-Layer inaktiv (pip install pysnmp).")
            return
        self._apply_model()
        # falls Portanzahl sich geaendert hat, Tabelle neu
        if len(self.cells) == 0 or max((i for (_k, i) in self.cells), default=0) != self.port_count:
            self._build_table()
        ip = self.ip_var.get().strip()
        comm = self.comm_var.get().strip() or "public"
        if not ip:
            messagebox.showwarning(APP_NAME, "Bitte IP-Adresse eingeben.")
            return
        self._poll_running = True
        self.status_var.set("Polling %s ..." % ip)

        def work():
            data = {i: dict(admin=2, oper=2, speed=0, poe=2, ip="", mac="", desc="", vlan="")
                    for i in range(1, self.port_count + 1)}
            bp_of_if = {}
            reached = False
            sysname = ""          # v1.8.0: vor dem try belegen (sonst NameError in apply)
            try:
                def tail_int(oid, base):
                    return oid[len(base) + 1:]

                b = SW_OID["ifAdminStatus"]
                for oid, pretty, _raw in sw_snmp_walk(ip, comm, b):
                    if oid.startswith(b + "."):
                        try:
                            p = int(tail_int(oid, b))
                            if 1 <= p <= self.port_count:
                                data[p]["admin"] = int(pretty); reached = True
                        except Exception:
                            pass
                b = SW_OID["ifOperStatus"]
                for oid, pretty, _raw in sw_snmp_walk(ip, comm, b):
                    if oid.startswith(b + "."):
                        try:
                            p = int(tail_int(oid, b))
                            if 1 <= p <= self.port_count:
                                data[p]["oper"] = int(pretty)
                        except Exception:
                            pass
                b = SW_OID["ifSpeed"]
                for oid, pretty, _raw in sw_snmp_walk(ip, comm, b):
                    if oid.startswith(b + "."):
                        try:
                            p = int(tail_int(oid, b))
                            if 1 <= p <= self.port_count:
                                data[p]["speed"] = int(pretty)
                        except Exception:
                            pass
                b = SW_OID["ifAlias"]
                for oid, pretty, _raw in sw_snmp_walk(ip, comm, b):
                    if oid.startswith(b + "."):
                        try:
                            p = int(tail_int(oid, b))
                            if 1 <= p <= self.port_count:
                                data[p]["desc"] = pretty
                        except Exception:
                            pass
                # PoE: tail = grp.port
                b = SW_OID["poeAdminEnable"]
                for oid, pretty, _raw in sw_snmp_walk(ip, comm, b):
                    if oid.startswith(b + "."):
                        try:
                            p = int(oid.split(".")[-1])
                            if 1 <= p <= self.poe_ports:
                                data[p]["poe"] = int(pretty)
                        except Exception:
                            pass
                # ARP: mac -> ip
                arp = {}
                b = SW_OID["arp"]
                for oid, _pretty, raw in sw_snmp_walk(ip, comm, b):
                    if oid.startswith(b + "."):
                        tail = oid[len(b) + 1:].split(".")
                        if len(tail) >= 5 and raw and len(raw) >= 6:
                            ipaddr = ".".join(tail[-4:])
                            mac = ":".join("%02X" % x for x in raw[:6])
                            arp[mac] = ipaddr
                # FDB: mac -> bridgeport
                fdb = {}
                b = SW_OID["fdb"]
                for oid, pretty, _raw in sw_snmp_walk(ip, comm, b):
                    if oid.startswith(b + "."):
                        tail = oid[len(b) + 1:].split(".")
                        if len(tail) >= 6:
                            try:
                                mac = ":".join("%02X" % int(x) for x in tail[-6:])
                                fdb[mac] = int(pretty)
                            except Exception:
                                pass
                # bridgeport -> ifindex
                bpif = {}
                b = SW_OID["bpif"]
                for oid, pretty, _raw in sw_snmp_walk(ip, comm, b):
                    if oid.startswith(b + "."):
                        try:
                            bpif[int(oid.split(".")[-1])] = int(pretty)
                        except Exception:
                            pass
                # VLAN (PVID): Index = dot1dBasePort -> ueber bpif auf ifIndex
                for bp, ifidx in bpif.items():
                    bp_of_if[ifidx] = bp
                b = SW_OID["pvid"]
                for oid, pretty, _raw in sw_snmp_walk(ip, comm, b):
                    if oid.startswith(b + "."):
                        try:
                            bp = int(oid.split(".")[-1])
                            ifidx = bpif.get(bp, bp)
                            if 1 <= ifidx <= self.port_count:
                                data[ifidx]["vlan"] = int(pretty)
                        except Exception:
                            pass
                # MAC-Zuordnung: alle im FDB gelernten MACs je ifIndex sammeln
                macs_by_port = {}
                for mac, bp in fdb.items():
                    ifidx = bpif.get(bp)
                    if ifidx and 1 <= ifidx <= self.port_count:
                        macs_by_port.setdefault(ifidx, []).append(mac)
                for ifidx, macs in macs_by_port.items():
                    data[ifidx]["mac"] = ", ".join(sorted(macs))
                # IP-Zuordnung (MAC am Port -> IP aus ARP)
                for mac, bp in fdb.items():
                    ifidx = bpif.get(bp)
                    ipaddr = arp.get(mac)
                    if ipaddr and ifidx and 1 <= ifidx <= self.port_count:
                        if data[ifidx]["ip"] == "":
                            data[ifidx]["ip"] = ipaddr
                        else:
                            data[ifidx]["ip"] += " / " + ipaddr
                # sysName
                gi = ep_snmp_get(ip, comm, {"sysName": SW_OID["sysName"]})
                sysname = gi.get("sysName", "") if "__error__" not in gi else ""
                if sysname:
                    reached = True
            except Exception as e:
                self.ui(lambda e=e: self.status_var.set("Fehler: %s" % _short(e)))

            def apply():
                self._poll_running = False
                self.ports = data
                self.bp_of_if = bp_of_if
                for p in range(1, self.port_count + 1):
                    self._show_port(p)
                self._update_summary()
                if reached:
                    self.status_var.set("OK%s %s  %s" % (
                        (" [" + sysname + "]") if sysname else "", ip,
                        time.strftime("%H:%M:%S")))
                else:
                    self.status_var.set("KEINE ANTWORT von %s" % ip)
            self.ui(apply)
        self.submit(work)

    # ---- Management (SNMP SET) ----
    def _toggle_admin(self, p):
        if self._sync_lock or not self.mng_var.get():
            return
        if not SW_HAVE_SET:
            messagebox.showwarning(APP_NAME, "SNMP SET nicht verfuegbar.")
            return
        bv = self.toggles[("admin", p)][0]
        up = bv.get()
        ip = self.ip_var.get().strip()
        wc = self.wcomm_var.get().strip() or "private"
        self.status_var.set("SET Port %d Admin -> %s" % (p, "UP" if up else "DOWN"))

        def work():
            try:
                sw_snmp_set(ip, wc, SW_OID["ifAdminStatus"] + "." + str(p), 1 if up else 2)
                self.ui(lambda: self.after(1000, self.do_poll))
            except Exception as e:
                self.ui(lambda e=e: self.status_var.set("SET-Fehler: %s" % _short(e)))
        self.submit(work)

    def _toggle_poe(self, p):
        if self._sync_lock or not self.mng_var.get():
            return
        if p > self.poe_ports:
            return
        if not SW_HAVE_SET:
            messagebox.showwarning(APP_NAME, "SNMP SET nicht verfuegbar.")
            return
        bv = self.toggles[("poe", p)][0]
        on = bv.get()
        ip = self.ip_var.get().strip()
        wc = self.wcomm_var.get().strip() or "private"
        self.status_var.set("SET Port %d PoE -> %s" % (p, "EIN" if on else "AUS"))

        def work():
            try:
                sw_snmp_set(ip, wc, SW_OID["poeAdminEnable"] + ".1." + str(p), 1 if on else 2)
                self.ui(lambda: self.after(1000, self.do_poll))
            except Exception as e:
                self.ui(lambda e=e: self.status_var.set("SET-Fehler: %s" % _short(e)))
        self.submit(work)

    # ---- VLAN (PVID) setzen ----
    def _set_pvid(self, p, var):
        if not self.mng_var.get():
            return
        if not SW_HAVE_SET:
            messagebox.showwarning(APP_NAME, "SNMP SET nicht verfuegbar.")
            return
        try:
            vid = int(var.get().strip())
            if not (1 <= vid <= 4094):
                raise ValueError
        except Exception:
            messagebox.showwarning(APP_NAME, "VLAN-ID 1..4094 eingeben.")
            return
        if not messagebox.askyesno(APP_NAME, "Port %d auf VLAN %d (PVID) setzen?\n\n"
                                   "Achtung: Der Port muss im Ziel-VLAN als Member "
                                   "(untagged) angelegt sein, sonst lehnt der Switch ab."
                                   % (p, vid)):
            return
        ip = self.ip_var.get().strip()
        wc = self.wcomm_var.get().strip() or "private"
        bp = self.bp_of_if.get(p, p)
        self.status_var.set("SET Port %d PVID -> %d" % (p, vid))

        def work():
            try:
                sw_snmp_set(ip, wc, SW_OID["pvid"] + "." + str(bp), vid, unsigned=True)
                self.ui(lambda: self.after(1000, self.do_poll))
            except Exception as e:
                self.ui(lambda e=e: self.status_var.set("PVID-Fehler: %s" % _short(e)))
        self.submit(work)

    # ---- LLDP-Nachbarn ----
    def show_lldp(self):
        if not EP_HAVE_SNMP:
            messagebox.showwarning(APP_NAME, "pysnmp ist nicht installiert.")
            return
        ip = self.ip_var.get().strip()
        comm = self.comm_var.get().strip() or "public"
        if not ip:
            messagebox.showwarning(APP_NAME, "Bitte IP-Adresse eingeben.")
            return
        win = tk.Toplevel(self)
        win.title("LLDP-Nachbarn - %s" % ip)
        win.geometry("760x400")
        cols = ("Lokaler Port", "Nachbar (SysName)", "Nachbar-Port", "Port-Beschreibung")
        tv = ttk.Treeview(win, columns=cols, show="headings")
        for c, w in zip(cols, (100, 240, 160, 240)):
            tv.heading(c, text=c)
            tv.column(c, width=w, anchor="w")
        tv.pack(fill="both", expand=True, padx=6, pady=6)
        st = tk.StringVar(value="Lese LLDP-Tabelle ...")
        ttk.Label(win, textvariable=st).pack(anchor="w", padx=6, pady=(0, 6))

        def work():
            rows = {}

            def collect(key, field):
                b = SW_OID[key]
                for oid, pretty, raw in sw_snmp_walk(ip, comm, b):
                    if not oid.startswith(b + "."):
                        continue
                    tail = oid[len(b) + 1:].split(".")
                    if len(tail) < 3:
                        continue
                    k = (int(tail[-2]), tail[-1])
                    val = pretty
                    # MAC-artige Port-IDs lesbar machen
                    if raw and len(raw) == 6 and not pretty.isprintable():
                        val = ":".join("%02X" % x for x in raw)
                    elif pretty.startswith("0x") and raw and len(raw) == 6:
                        val = ":".join("%02X" % x for x in raw)
                    rows.setdefault(k, {})[field] = val
            try:
                collect("lldpRemSysName", "sys")
                collect("lldpRemPortId", "pid")
                collect("lldpRemPortDesc", "pdesc")
            except Exception as e:
                self.ui(lambda e=e: st.set("Fehler: %s" % _short(e)))
                return

            def apply():
                try:
                    for (lport, _idx) in sorted(rows):
                        d = rows[(lport, _idx)]
                        tv.insert("", "end", values=(lport, d.get("sys", ""),
                                                     d.get("pid", ""), d.get("pdesc", "")))
                    st.set("%d Nachbar(n) gefunden. (LLDP muss am Switch aktiv sein)"
                           % len(rows))
                except tk.TclError:
                    pass
            self.ui(apply)
        self.submit(work)

    # ---- Auto-Poll ----
    def _schedule_auto(self):
        if self._auto_after is not None:
            try:
                self.after_cancel(self._auto_after)
            except Exception:
                pass
            self._auto_after = None
        try:
            iv = int(self.poll_var.get())
        except Exception:
            iv = 0
        if iv > 0:
            self._auto_after = self.after(iv * 1000, self._auto_tick)

    def _auto_tick(self):
        # v1.8.0: ohne pysnmp/IP kein Poll (sonst Warnfenster bei jedem Tick)
        if EP_HAVE_SNMP and self.ip_var.get().strip():
            self.do_poll()
        self._schedule_auto()

    # ---- Excel-Export ----
    def _ensure_openpyxl(self):
        """openpyxl bei Bedarf nachinstallieren (nur im Quellcode-Betrieb)."""
        global SW_HAVE_XLSX
        if SW_HAVE_XLSX:
            return True
        if getattr(sys, "frozen", False):
            return False   # EXE: kann nicht nachinstallieren -> neu bauen
        try:
            import subprocess
            self.status_var.set("Installiere openpyxl ...")
            self.update_idletasks()
            subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl"])
            import importlib
            importlib.import_module("openpyxl")
            SW_HAVE_XLSX = True
            return True
        except Exception:
            return False

    def _switch_rows(self):
        """Liefert (header, data_rows) fuer Excel/CSV."""
        header = ["Port", "Admin", "Link", "Speed", "PoE",
                  "IP-Adresse", "MAC-Adressen", "Beschreibung"]
        rows = []
        for i in range(1, self.port_count + 1):
            d = self.ports.get(i, {})
            admin = "UP" if d.get("admin") == 1 else "DOWN"
            if d.get("admin") != 1:
                link = "DISABLED"
            else:
                link = "UP" if d.get("oper") == 1 else "DOWN"
            speed = sw_speed_str(d.get("speed")) if d.get("oper") == 1 else ""
            poe = "n/a" if i > self.poe_ports else ("EIN" if d.get("poe") == 1 else "AUS")
            rows.append([i, admin, link, speed, poe,
                         d.get("ip", ""), d.get("mac", ""), d.get("desc", "")])
        return header, rows

    def _export_csv(self):
        """Fallback ohne openpyxl: CSV (Semikolon, UTF-8 BOM) fuer Excel."""
        import csv
        model = self.model_var.get()
        ip = self.ip_var.get().strip()
        header, rows = self._switch_rows()
        safe_ip = (ip or "switch").replace(".", "-").replace(":", "-")
        fname = "Switch_Portuebersicht_%s_%s_%s.csv" % (
            model.replace(" ", "").replace("(", "").replace(")", ""),
            safe_ip, time.strftime("%Y%m%d_%H%M%S"))
        path = os.path.join(_downloads_dir(), fname)
        with open(path, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh, delimiter=";")
            w.writerow(["Cisco Switch Port-Uebersicht"])
            w.writerow(["Modell", model, "IP", ip or "-",
                        "Stand", time.strftime("%Y-%m-%d %H:%M:%S")])
            w.writerow([])
            w.writerow(header)
            for r in rows:
                w.writerow(r)
        return path

    def export_excel(self):
        empty = (not self.ports or all(
            d["admin"] == 2 and d["oper"] == 2 and not d["mac"] and not d["ip"]
            for d in self.ports.values()))
        if empty:
            if not messagebox.askyesno(APP_NAME, "Es liegen noch keine gepollten "
                                       "Daten vor. Trotzdem eine (leere) Tabelle "
                                       "exportieren?"):
                return
        # openpyxl fehlt -> nachinstallieren oder CSV-Fallback
        if not SW_HAVE_XLSX and not self._ensure_openpyxl():
            try:
                path = self._export_csv()
                self.status_var.set("CSV gespeichert: %s" % path)
                messagebox.showinfo(APP_NAME,
                                    "openpyxl nicht verfuegbar - stattdessen CSV "
                                    "exportiert (oeffnet direkt in Excel):\n\n%s\n\n"
                                    "Fuer echtes .xlsx die EXE mit build_exe.bat neu "
                                    "bauen oder 'pip install openpyxl'." % path)
            except Exception as e:
                messagebox.showerror(APP_NAME, "Export fehlgeschlagen:\n%s" % _short(e))
            return
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            from openpyxl.utils import get_column_letter

            model = self.model_var.get()
            ip = self.ip_var.get().strip()
            ts = time.strftime("%Y-%m-%d %H:%M:%S")

            wb = Workbook()
            ws = wb.active
            ws.title = "Port-Uebersicht"

            HDR_FILL = PatternFill("solid", fgColor="1F3B57")
            HDR_FONT = Font(bold=True, color="FFFFFF", size=11)
            TITLE_FONT = Font(bold=True, size=15, color="1F3B57")
            SUB_FONT = Font(size=10, color="555555")
            CENTER = Alignment(horizontal="center", vertical="center")
            LEFT = Alignment(horizontal="left", vertical="center")
            WRAP = Alignment(horizontal="left", vertical="center", wrap_text=True)
            thin = Side(style="thin", color="C9D3DC")
            BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
            GREEN = PatternFill("solid", fgColor="D6F0DA")
            REDF = PatternFill("solid", fgColor="F6D9D9")
            GREY = PatternFill("solid", fgColor="ECEFF2")
            STRIPE = PatternFill("solid", fgColor="F6F8FA")

            cols = [("Port", 7), ("Admin", 10), ("Link", 12), ("Speed", 10),
                    ("PoE", 8), ("IP-Adresse", 22), ("MAC-Adressen", 46),
                    ("Beschreibung", 24)]
            ncol = len(cols)

            # Titel + Kopfzeilen
            ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncol)
            ws.cell(row=1, column=1, value="Cisco Switch Port-Uebersicht").font = TITLE_FONT
            ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncol)
            up = sum(1 for d in self.ports.values() if d["oper"] == 1)
            poe_n = sum(1 for d in self.ports.values() if d["poe"] == 1)
            dis = sum(1 for d in self.ports.values() if d["admin"] != 1)
            sub = ("Modell: %s     IP: %s     Ports: %d (PoE %d)     "
                   "Aktiv: %d   PoE aktiv: %d   Gesperrt: %d     Stand: %s"
                   % (model, ip or "-", self.port_count, self.poe_ports,
                      up, poe_n, dis, ts))
            c = ws.cell(row=2, column=1, value=sub)
            c.font = SUB_FONT

            # Tabellenkopf (Zeile 4)
            HROW = 4
            for j, (lab, w) in enumerate(cols, start=1):
                cell = ws.cell(row=HROW, column=j, value=lab)
                cell.fill = HDR_FILL
                cell.font = HDR_FONT
                cell.alignment = CENTER
                cell.border = BORDER
                ws.column_dimensions[get_column_letter(j)].width = w

            # Datenzeilen
            for i in range(1, self.port_count + 1):
                d = self.ports.get(i, {})
                admin = "UP" if d.get("admin") == 1 else "DOWN"
                if d.get("admin") != 1:
                    link = "DISABLED"
                else:
                    link = "UP" if d.get("oper") == 1 else "DOWN"
                speed = sw_speed_str(d.get("speed")) if d.get("oper") == 1 else ""
                poe = "n/a" if i > self.poe_ports else ("EIN" if d.get("poe") == 1 else "AUS")
                vals = [i, admin, link, speed, poe, d.get("ip", ""),
                        d.get("mac", ""), d.get("desc", "")]
                row = HROW + i
                for j, v in enumerate(vals, start=1):
                    cell = ws.cell(row=row, column=j, value=v)
                    cell.border = BORDER
                    cell.alignment = (WRAP if j == 7 else
                                      (LEFT if j in (6, 8) else CENTER))
                    if i % 2 == 0:
                        cell.fill = STRIPE
                # Farbige Statuszellen
                link_cell = ws.cell(row=row, column=3)
                link_cell.fill = GREEN if link == "UP" else (GREY if link == "DISABLED" else REDF)
                poe_cell = ws.cell(row=row, column=5)
                if poe == "EIN":
                    poe_cell.fill = GREEN

            # Fixieren + Filter
            ws.freeze_panes = "A%d" % (HROW + 1)
            ws.auto_filter.ref = "A%d:%s%d" % (HROW, get_column_letter(ncol),
                                               HROW + self.port_count)

            safe_ip = (ip or "switch").replace(".", "-").replace(":", "-")
            fname = "Switch_Portuebersicht_%s_%s_%s.xlsx" % (
                model.replace(" ", "").replace("(", "").replace(")", ""),
                safe_ip, time.strftime("%Y%m%d_%H%M%S"))
            path = os.path.join(_downloads_dir(), fname)
            wb.save(path)
            self.status_var.set("Excel gespeichert: %s" % path)
            messagebox.showinfo(APP_NAME, "Excel-Tabelle gespeichert:\n\n%s" % path)
        except Exception as e:
            messagebox.showerror(APP_NAME, "Excel-Export fehlgeschlagen:\n%s" % _short(e))

    def save_state(self):
        try:
            _old_iv = (getattr(self, "cfg", None) or {}).get("poll_interval")
            # v1.8.0: vorhandene Keys erhalten (update statt Neuaufbau)
            if not isinstance(getattr(self, "cfg", None), dict):
                self.cfg = {}
            self.cfg.update({
                "model": self.model_var.get(),
                "ip": self.ip_var.get().strip(),
                "community": self.comm_var.get().strip(),
                "management": bool(self.mng_var.get()),
                "write_community": self.wcomm_var.get(),
                "poll_interval": int(self.poll_var.get()) if self.poll_var.get().isdigit() else 30,
                "port_count": int(self.pc_var.get()) if self.pc_var.get().isdigit() else 28,
                "poe_ports": int(self.poe_var.get()) if self.poe_var.get().isdigit() else 0,
            })
            sw_save_config(self.cfg)
            # v1.9.3: Countdown nur bei geaendertem Intervall neu starten (sonst
            # verhindert haeufiges Reiter-Wechseln den Auto-Poll)
            if self.cfg.get("poll_interval") != _old_iv:
                self._schedule_auto()
        except Exception:
            pass


# ============================================================================
# ============================================================================
#  MODUL 7  -  CLICKSHARE  Barco CX Series (REST API v2, Port 4003)
#             (portiert aus Q-SYS Plugin ClickShare CX Series v1.2 / CX30)
# ============================================================================
# ============================================================================
CS_HAVE_HTTP = requests is not None
if CS_HAVE_HTTP:
    try:
        import urllib3
        urllib3.disable_warnings()
    except Exception:
        pass

CS_SAVER_TIMEOUTS = ["Infinite", "1", "5", "10", "15", "30", "45", "60"]


def cs_request(method, ip, user, pw, path, data=None, timeout=8):
    """REST-Aufruf gegen https://<ip>:4003/v2/<path> (Basic Auth, self-signed).
    Rueckgabe: (status_code, body(json|text), err|None). code 0 = Netzfehler."""
    if requests is None:
        return (None, None, "Modul 'requests' fehlt")
    url = "https://%s:4003/v2/%s" % (ip, path)
    try:
        r = requests.request(method.upper(), url, auth=(user, pw), timeout=timeout,
                             verify=False,
                             headers={"Content-Type": "application/json",
                                      "accept": "*/*"},
                             data=data)
        try:
            body = r.json()
        except Exception:
            body = r.text
        return (r.status_code, body, None)
    except Exception as e:
        return (0, None, str(e))


def cs_config_path():
    return os.path.join(_base_dir(), "clickshare_config.json")


def cs_load_config():
    try:
        with open(cs_config_path(), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def cs_save_config(cfg):
    try:
        with open(cs_config_path(), "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


class ClickShareModule(ttk.Frame):
    """Layer: Barco ClickShare CX Series (REST API v2). Monitoring + Reboot +
    Steuer-Toggles (CEC, Audio, Netzwerk-Info, Wallpaper, Cinema, Screensaver)."""

    def __init__(self, parent):
        super().__init__(parent)
        self.cfg = cs_load_config()
        self.ui_q = queue.Queue()
        self._sync_lock = False
        self._poll_running = False
        self._auto_after = None
        self._saver_idx = 0
        self._build()
        self._pump()
        self._schedule_auto()

    def _pump(self):
        # Robust: ein fehlerhafter Callback darf die UI-Queue nicht beenden
        # (sonst friert der Layer still ein).
        while True:
            try:
                fn = self.ui_q.get_nowait()
            except queue.Empty:
                break
            try:
                fn()
            except Exception as exc:
                print("[UI] Callback-Fehler in %s: %s" % (type(self).__name__, exc))
        self.after(60, self._pump)

    def ui(self, fn):
        self.ui_q.put(fn)

    def submit(self, fn):
        threading.Thread(target=fn, daemon=True).start()

    def _build(self):
        top = ttk.LabelFrame(self, text="Verbindung")
        top.pack(fill="x", padx=8, pady=6)
        ttk.Label(top, text="IP-Adresse").grid(row=0, column=0, sticky="e", padx=4, pady=3)
        self.ip_var = tk.StringVar(value=self.cfg.get("ip", "192.168.1.100"))
        e_ip = ttk.Entry(top, textvariable=self.ip_var, width=16)
        e_ip.grid(row=0, column=1, padx=4, pady=3)
        ttk.Label(top, text="Benutzer").grid(row=0, column=2, sticky="e", padx=4)
        self.user_var = tk.StringVar(value=self.cfg.get("user", "admin"))
        e_user = ttk.Entry(top, textvariable=self.user_var, width=16)
        e_user.grid(row=0, column=3, padx=4, pady=3)
        ttk.Label(top, text="Passwort").grid(row=0, column=4, sticky="e", padx=4)
        self.pass_var = tk.StringVar(value=self.cfg.get("password", ""))
        e_pass = ttk.Entry(top, textvariable=self.pass_var, width=16, show="*")
        e_pass.grid(row=0, column=5, padx=4, pady=3)
        self._aw = watch_addr(self, [e_ip], self.addr_reload, [e_user, e_pass], name="ClickShare")
        ttk.Label(top, text="Paired Buttons").grid(row=1, column=0, sticky="e", padx=4)
        self.btns_var = tk.StringVar(value=str(self.cfg.get("buttons", 1)))
        ttk.Entry(top, textvariable=self.btns_var, width=6).grid(row=1, column=1, padx=4, pady=3, sticky="w")
        ttk.Label(top, text="Poll-Intervall (s)").grid(row=1, column=2, sticky="e", padx=4)
        self.poll_var = tk.StringVar(value=str(self.cfg.get("poll_interval", 20)))
        ttk.Entry(top, textvariable=self.poll_var, width=6).grid(row=1, column=3, padx=4, pady=3, sticky="w")

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=8, pady=(0, 4))
        ttk.Button(bar, text="Verbinden / Aktualisieren", command=self.do_poll).pack(side="left", padx=4)
        ttk.Button(bar, text="Reboot", command=self.reboot).pack(side="left", padx=4)
        ttk.Button(bar, text="Standby", command=self.standby).pack(side="left", padx=4)
        self.status_var = tk.StringVar(value="Bereit")
        ttk.Label(bar, textvariable=self.status_var, foreground="#0A84FF").pack(side="left", padx=10)

        # Scrollbarer Inhalt
        outer = ttk.Frame(self)
        outer.pack(fill="both", expand=True, padx=8, pady=6)
        self.canvas = tk.Canvas(outer, highlightthickness=0)
        vbar = ttk.Scrollbar(outer, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vbar.set)
        vbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        body = ttk.Frame(self.canvas)
        win = self.canvas.create_window((0, 0), window=body, anchor="nw")
        body.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(win, width=e.width))

        self.var = {}

        def kv_frame(parent, title, rows):
            lf = ttk.LabelFrame(parent, text=title)
            lf.pack(fill="x", padx=4, pady=4)
            for r, (key, lab) in enumerate(rows):
                ttk.Label(lf, text=lab + ":", width=18, anchor="w").grid(row=r, column=0, sticky="w", padx=6, pady=1)
                v = tk.StringVar(value="-")
                self.var[key] = v
                ttk.Label(lf, textvariable=v, foreground="#0A84FF", anchor="w").grid(row=r, column=1, sticky="w", padx=6)
            return lf

        kv_frame(body, "System", [
            ("online", "Online"), ("model", "Modell"), ("modelname", "Modellname"),
            ("serial", "Seriennummer"), ("article", "Artikelnummer"),
            ("hw", "Hardware-Version"), ("sharing", "Sharing aktiv"),
        ])
        kv_frame(body, "Video", [
            ("vout_conn", "Ausgang verbunden"), ("vout_res", "Bevorzugte Aufloesung"),
            ("vin_signal", "Eingang Signal"), ("vin_src", "Quelle"),
        ])
        kv_frame(body, "Peripherie", [
            ("cam", "Kamera"), ("mic", "Mikrofon"),
            ("spk", "Lautsprecher"), ("touch", "Touchscreen"),
        ])

        # Buttons (paired)
        self.btn_frame = ttk.LabelFrame(body, text="Base Units / Buttons")
        self.btn_frame.pack(fill="x", padx=4, pady=4)
        self.btn_rows = []
        self._build_button_rows()

        # Steuerung (Toggles)
        ctl = ttk.LabelFrame(body, text="Steuerung")
        ctl.pack(fill="x", padx=4, pady=4)
        self.tg = {}
        toggles = [("cec", "CEC", "configuration/video", "cecEnabled"),
                   ("audio", "Audio", "configuration/audio", "enabled"),
                   ("net", "Netzwerk-Info anzeigen", "configuration/personalization", "showNetworkInfo"),
                   ("wall", "Wallpaper anzeigen", "configuration/personalization", "showWallpaper"),
                   ("cinema", "Cinema-/Theater-Modus", "configuration/personalization", "theaterMode")]
        for r, (key, lab, path, jkey) in enumerate(toggles):
            bv = tk.BooleanVar(value=False)
            cb = ttk.Checkbutton(ctl, text=lab, variable=bv,
                                 command=lambda k=key: self._toggle(k))
            cb.grid(row=r, column=0, sticky="w", padx=6, pady=2)
            self.tg[key] = dict(var=bv, cb=cb, path=path, jkey=jkey)
        # Screensaver
        ttk.Label(ctl, text="Screensaver-Timeout:").grid(row=len(toggles), column=0, sticky="w", padx=6, pady=(6, 2))
        self.saver_var = tk.StringVar(value="-")
        ttk.Label(ctl, textvariable=self.saver_var, foreground="#0A84FF",
                  width=10).grid(row=len(toggles), column=1, sticky="w")
        ttk.Button(ctl, text="Naechster Wert", command=self._cycle_saver).grid(
            row=len(toggles), column=2, sticky="w", padx=6)

        if not CS_HAVE_HTTP:
            self.status_var.set("Modul 'requests' fehlt - ClickShare-Layer inaktiv "
                                "(pip install requests).")

    def _build_button_rows(self):
        for w in self.btn_frame.winfo_children():
            w.destroy()
        self.btn_rows = []
        try:
            n = max(1, int(self.btns_var.get()))
        except Exception:
            n = 1
        hdr = ["#", "Verbunden", "Status", "Seriennr.", "MAC", "Firmware"]
        for c, h in enumerate(hdr):
            ttk.Label(self.btn_frame, text=h, font=("Segoe UI", 9, "bold")).grid(
                row=0, column=c, padx=4, pady=2, sticky="w")
        for i in range(1, n + 1):
            row = {}
            ttk.Label(self.btn_frame, text=str(i), width=3).grid(row=i, column=0, padx=4, sticky="w")
            for c, key in enumerate(("conn", "status", "serial", "mac", "fw"), start=1):
                v = tk.StringVar(value="-")
                row[key] = v
                ttk.Label(self.btn_frame, textvariable=v, width=(10 if key in ("conn", "status") else 18),
                          anchor="w").grid(row=i, column=c, padx=4, sticky="w")
            self.btn_rows.append(row)

    # ---- Poll ----
    # v1.11.0: neue Adresse sofort uebernehmen und neu abfragen
    def addr_reload(self):
        ip = addr_clean(self.ip_var.get())
        if ip != self.ip_var.get().strip():
            self.ip_var.set(ip)
        self.save_state()
        studio_recheck(self, 1200)
        if not ip:
            return
        if not CS_HAVE_HTTP:
            studio_toast("ClickShare: Adresse gespeichert (Bibliothek fehlt)", "warn")
            return
        if not (True):
            studio_toast("ClickShare: Adresse gespeichert - Zugangsdaten fehlen", "warn")
            return
        studio_toast("ClickShare: lade %s ..." % ip)
        when_idle(self, self.do_poll)

    def status_targets(self):
        ip = addr_clean(self.ip_var.get())
        return [(ip, 4003)] if ip else []

    def do_poll(self):
        if self._poll_running:
            return
        if not CS_HAVE_HTTP:
            messagebox.showwarning(APP_NAME, "Modul 'requests' fehlt (pip install requests).")
            return
        ip = self.ip_var.get().strip()
        user = self.user_var.get().strip()
        pw = self.pass_var.get()
        if not ip:
            messagebox.showwarning(APP_NAME, "Bitte IP-Adresse eingeben.")
            return
        # Button-Zeilen ggf. an Anzahl anpassen
        try:
            n = max(1, int(self.btns_var.get()))
        except Exception:
            n = 1
        if len(self.btn_rows) != n:
            self._build_button_rows()
        self._poll_running = True
        self.status_var.set("Abfrage %s ..." % ip)

        def work():
            out = {}
            reached = False
            try:
                # device-identity
                code, body, err = cs_request("GET", ip, user, pw,
                                             "configuration/system/device-identity")
                if code == 401:
                    self.ui(lambda: self.status_var.set("Zugangsdaten ungueltig (401)"))
                    self._poll_running = False
                    return
                if code == 200 and isinstance(body, dict):
                    reached = True
                    out["model"] = body.get("productName", "")
                    out["modelname"] = body.get("modelName", "")
                    out["serial"] = body.get("serialNumber", "")
                    out["article"] = body.get("articleNumber", "")
                    out["hw"] = body.get("hardwareVersion", "")
                # system/status -> sharing
                code, body, err = cs_request("GET", ip, user, pw, "configuration/system/status")
                if code == 200 and isinstance(body, dict):
                    out["sharing"] = "Ja" if body.get("sharing") else "Nein"
                # video-outputs
                code, body, err = cs_request("GET", ip, user, pw, "configuration/video-outputs")
                vo = body[0] if isinstance(body, list) and body else (body if isinstance(body, dict) else {})
                if isinstance(vo, dict):
                    out["vout_conn"] = "Ja" if vo.get("connected") else "Nein"
                    out["vout_res"] = vo.get("preferredResolution", "") or ""
                # input-cards (nur CX-50)
                if out.get("model") == "CX-50":
                    code, body, err = cs_request("GET", ip, user, pw, "configuration/input-cards")
                    vi = body[0] if isinstance(body, list) and body else (body if isinstance(body, dict) else {})
                    if isinstance(vi, dict):
                        out["vin_signal"] = "Ja" if vi.get("hasSignal") else "Nein"
                        out["vin_src"] = vi.get("sourceName", "") or ""
                else:
                    out["vin_src"] = "nicht unterstuetzt"
                # buttons
                code, body, err = cs_request("GET", ip, user, pw, "configuration/buttons")
                out["_buttons"] = body if isinstance(body, list) else []
                # peripherals
                code, body, err = cs_request("GET", ip, user, pw, "configuration/peripherals")
                out["_periph"] = body if isinstance(body, list) else []
                # Steuer-Zustaende
                code, body, err = cs_request("GET", ip, user, pw, "configuration/video")
                if isinstance(body, dict):
                    out["_cec"] = bool(body.get("cecEnabled"))
                code, body, err = cs_request("GET", ip, user, pw, "configuration/audio")
                if isinstance(body, dict):
                    out["_audio"] = bool(body.get("enabled"))
                code, body, err = cs_request("GET", ip, user, pw, "configuration/personalization")
                if isinstance(body, dict):
                    out["_net"] = bool(body.get("showNetworkInfo"))
                    out["_wall"] = bool(body.get("showWallpaper"))
                    tm = body.get("theaterMode")
                    out["_cinema"] = bool(tm.get("enabled")) if isinstance(tm, dict) else False
                    ss = body.get("screensaver")
                    if isinstance(ss, dict):
                        out["_saver"] = str(ss.get("timeout", ""))
            except Exception as e:
                self.ui(lambda e=e: self.status_var.set("Fehler: %s" % _short(e)))

            def apply():
                out["online"] = "Ja" if reached else "Nein"
                for k in ("online", "model", "modelname", "serial", "article", "hw",
                          "sharing", "vout_conn", "vout_res", "vin_signal", "vin_src"):
                    if k in out:
                        self.var[k].set(out[k] if out[k] != "" else "-")
                # Peripherie
                self._apply_periph(out.get("_periph", []))
                # Buttons
                self._apply_buttons(out.get("_buttons", []))
                # Toggles
                self._sync_lock = True
                for key, jstate in (("cec", "_cec"), ("audio", "_audio"),
                                    ("net", "_net"), ("wall", "_wall"), ("cinema", "_cinema")):
                    if jstate in out:
                        self.tg[key]["var"].set(out[jstate])
                self._sync_lock = False
                if "_saver" in out:
                    self.saver_var.set(out["_saver"] or "-")
                    if out["_saver"] in CS_SAVER_TIMEOUTS:
                        self._saver_idx = CS_SAVER_TIMEOUTS.index(out["_saver"])
                if reached:
                    self.status_var.set("OK %s  %s" % (ip, time.strftime("%H:%M:%S")))
                else:
                    self.status_var.set("KEINE ANTWORT von %s" % ip)
                self._poll_running = False
            self.ui(apply)
        self.submit(work)

    def _apply_buttons(self, lst):
        n = len(self.btn_rows)
        for i in range(n):
            row = self.btn_rows[i]
            if i < len(lst) and isinstance(lst[i], dict):
                b = lst[i]
                row["conn"].set("Ja" if b.get("connected") else "Nein")
                row["status"].set(str(b.get("status", "")))
                row["serial"].set(str(b.get("serialNumber", "")))
                row["mac"].set(str(b.get("macAddress", "")))
                row["fw"].set(str(b.get("firmwareVersion", "")))
            else:
                for k in ("conn", "status", "serial", "mac", "fw"):
                    row[k].set("-" if k in ("conn",) else ("Kein Button" if k == "status" else ""))

    def _apply_periph(self, periph):
        cam = mic = spk = touch = None
        for p in periph:
            if not isinstance(p, dict) or not p.get("pluggedIn"):
                continue
            name = p.get("name", "")
            if cam is None and p.get("cameras"):
                for c in p["cameras"]:
                    if c.get("capable"):
                        cam = (name, c.get("inUse")); break
            if mic is None and p.get("microphones") and p.get("speakers"):
                m = next((x for x in p["microphones"] if x.get("capable")), None)
                s = next((x for x in p["speakers"] if x.get("capable")), None)
                if m and s:
                    mic = (name, m.get("inUse")); spk = (name, s.get("inUse"))
            if touch is None and p.get("touchscreens"):
                for tsv in p["touchscreens"]:
                    if tsv.get("capable"):
                        touch = (name, tsv.get("inUse")); break

        def fmt(x):
            if not x:
                return "nicht verbunden"
            return "%s (%s)" % (x[0] or "?", "aktiv" if x[1] else "bereit")
        self.var["cam"].set(fmt(cam))
        self.var["mic"].set(fmt(mic))
        self.var["spk"].set(fmt(spk))
        self.var["touch"].set(fmt(touch))

    # ---- Aktionen ----
    def reboot(self):
        if not CS_HAVE_HTTP:
            return
        ip = self.ip_var.get().strip()
        if not ip:
            return
        if not messagebox.askyesno(APP_NAME, "ClickShare %s wirklich neu starten?" % ip):
            return
        user = self.user_var.get().strip()
        pw = self.pass_var.get()
        self.status_var.set("Reboot gesendet ...")

        def work():
            code, body, err = cs_request("POST", ip, user, pw, "operations/reboot", data="")
            self.ui(lambda: self.status_var.set(
                "Reboot OK" if code in (200, 0) else "Reboot Fehler %s" % code))
        self.submit(work)

    def standby(self):
        # POST /v2/operations/standby - Endpunkt analog zu operations/reboot
        # (REST v2 CX-Serie). Bei 404 kennt die Firmware den Endpunkt nicht.
        if not CS_HAVE_HTTP:
            return
        ip = self.ip_var.get().strip()
        if not ip:
            return
        user = self.user_var.get().strip()
        pw = self.pass_var.get()
        self.status_var.set("Standby gesendet ...")

        def work():
            code, body, err = cs_request("POST", ip, user, pw, "operations/standby", data="")
            if code in (200, 202, 204):
                msg = "Standby OK"
            elif code == 404:
                msg = "Standby nicht unterstuetzt (404) - Firmware pruefen"
            elif code == 0:
                msg = "Standby: Netzfehler %s" % _short(err)
            else:
                msg = "Standby Fehler %s" % code
            self.ui(lambda: self.status_var.set(msg))
        self.submit(work)

    def _toggle(self, key):
        if self._sync_lock:
            return
        if not CS_HAVE_HTTP:
            return
        info = self.tg[key]
        on = info["var"].get()
        ip = self.ip_var.get().strip()
        user = self.user_var.get().strip()
        pw = self.pass_var.get()
        if info["jkey"] == "theaterMode":
            data = json.dumps({"theaterMode": {"enabled": on}})
        else:
            data = json.dumps({info["jkey"]: on})
        path = info["path"]
        self.status_var.set("Setze %s -> %s" % (key, "EIN" if on else "AUS"))

        def work():
            code, body, err = cs_request("PATCH", ip, user, pw, path, data=data)
            if code == 200:
                self.ui(lambda: self.status_var.set("%s gesetzt" % key))
            else:
                self.ui(lambda: self.status_var.set("%s Fehler %s" % (key, code)))
                self.ui(lambda: self.after(300, self.do_poll))
        self.submit(work)

    def _cycle_saver(self):
        if not CS_HAVE_HTTP:
            return
        self._saver_idx = (self._saver_idx + 1) % len(CS_SAVER_TIMEOUTS)
        val = CS_SAVER_TIMEOUTS[self._saver_idx]
        ip = self.ip_var.get().strip()
        user = self.user_var.get().strip()
        pw = self.pass_var.get()
        data = json.dumps({"screensaver": {"timeout": val}})
        self.saver_var.set(val)
        self.status_var.set("Screensaver-Timeout -> %s" % val)

        def work():
            code, body, err = cs_request("PATCH", ip, user, pw,
                                         "configuration/personalization", data=data)
            self.ui(lambda: self.status_var.set(
                "Screensaver %s gesetzt" % val if code == 200 else "Fehler %s" % code))
        self.submit(work)

    # ---- Auto-Poll ----
    def _schedule_auto(self):
        if self._auto_after is not None:
            try:
                self.after_cancel(self._auto_after)
            except Exception:
                pass
            self._auto_after = None
        try:
            iv = int(self.poll_var.get())
        except Exception:
            iv = 0
        if iv > 0:
            self._auto_after = self.after(iv * 1000, self._auto_tick)

    def _auto_tick(self):
        if CS_HAVE_HTTP and self.ip_var.get().strip():
            self.do_poll()
        self._schedule_auto()

    def save_state(self):
        try:
            _old_iv = (getattr(self, "cfg", None) or {}).get("poll_interval")
            # v1.8.0: vorhandene Keys erhalten (update statt Neuaufbau)
            if not isinstance(getattr(self, "cfg", None), dict):
                self.cfg = {}
            self.cfg.update({
                "ip": self.ip_var.get().strip(),
                "user": self.user_var.get().strip(),
                "password": self.pass_var.get(),
                "buttons": int(self.btns_var.get()) if self.btns_var.get().isdigit() else 1,
                "poll_interval": int(self.poll_var.get()) if self.poll_var.get().isdigit() else 20,
            })
            cs_save_config(self.cfg)
            # v1.9.3: Countdown nur bei geaendertem Intervall neu starten (sonst
            # verhindert haeufiges Reiter-Wechseln den Auto-Poll)
            if self.cfg.get("poll_interval") != _old_iv:
                self._schedule_auto()
        except Exception:
            pass


# ============================================================================
# ============================================================================
#  MODUL 8  -  TOUCHPANEL  Crestron TSW-770 Emulator (CIP) + Remote-API
#             NEUES UCI: 8 Relais-Toggle (aus TSW770_Emulator.py)
# ============================================================================
# ============================================================================
import binascii as _binascii

TP_DEF_HOST = "192.168.1.100"
TP_DEF_CIP_PORT = 41794
TP_DEF_IPID = "03"
TP_DEF_API_HOST = "0.0.0.0"
TP_DEF_API_PORT = 5050
TP_NREL = 8                      # Anzahl simulierter Relais / Toggle-Tasten

CIP_TX = {
    "d":  b"\x05\x00\x06\x00\x00\x03\x00",
    "db": b"\x05\x00\x06\x00\x00\x03\x27",
    "a":  b"\x05\x00\x08\x00\x00\x05\x14",
    "s":  b"\x12\x00\x00\x00\x00\x00\x00\x34",
}
CIP_HEARTBEAT = b"\x0D\x00\x02\x00\x00"
CIP_UPDATE_REQ = b"\x05\x00\x05\x00\x00\x02\x03\x00"
CIP_EOQ_ACK = b"\x05\x00\x05\x00\x00\x02\x03\x1d"


class CIPPanel:
    """Emuliert ein Crestron Panel als CIP-Client (TCP 41794)."""

    def __init__(self, log_cb=None, link_cb=None, join_cb=None):
        self.log_cb = log_cb
        self.link_cb = link_cb
        self.join_cb = join_cb
        self.host = TP_DEF_HOST
        self.port = TP_DEF_CIP_PORT
        self.ipid = bytes([int(TP_DEF_IPID, 16)])
        self.timeout = 2
        self.socket = None
        self.connected = False
        self._link = False
        self._run = False
        self._restart = False
        self._gen = 0                    # Generation (schnelles Trennen/Verbinden)
        self._rxbuf = b""                # Empfangspuffer (Pakete ueber Segmentgrenzen)
        self._sock_ready = False         # Socket verbunden (erst dann lesen/schreiben)
        self.tx_queue = queue.Queue()
        self.event_queue = queue.Queue()
        self.join = {"in": {"d": {}, "a": {}, "s": {}},
                     "out": {"d": {}, "a": {}, "s": {}}}
        self.buttons_pressed = {}
        self.btn_lock = threading.Lock()

    def configure(self, host, port, ipid_hex):
        self.host = host
        self.port = int(port)
        self.ipid = bytes([int(ipid_hex, 16) & 0xFF])

    def start(self):
        if self._run:
            return
        self._run = True
        self._restart = False
        # v1.8.0: Generation - alte Threads (nach schnellem Stop/Start) beenden sich
        self._gen += 1
        self._rxbuf = b""
        self._log("CIP start -> Ziel %s:%d  IP-ID 0x%s"
                  % (self.host, self.port, _binascii.hexlify(self.ipid).decode()))
        for fn, nm in ((self._connection_loop, "CIP-Conn"), (self._send_loop, "CIP-Send"),
                       (self._recv_loop, "CIP-Recv"), (self._event_loop, "CIP-Event")):
            threading.Thread(target=fn, args=(self._gen,), name=nm, daemon=True).start()

    def stop(self):
        self._run = False
        self.connected = False
        self._sock_ready = False
        self._set_link(False)
        try:
            if self.socket:
                self.socket.close()
        except OSError:
            pass
        # v1.9.3: nichts Altes nach dem naechsten Verbinden senden (gehaltene Tasten, Queue)
        with self.btn_lock:
            self.buttons_pressed.clear()
        while not self.tx_queue.empty():
            try:
                self.tx_queue.get_nowait()
            except queue.Empty:
                break
        self._log("CIP gestoppt")

    def _req_restart(self, gen, sock):
        """Neuverbindung nur fuer die eigene Generation und den aktuellen Socket."""
        if self._alive(gen) and sock is self.socket:
            self._restart = True

    def is_running(self):
        return self._run

    def set(self, sigtype, join, value):
        if sigtype == "d":
            value = 1 if value else 0
        elif sigtype == "a":
            value = max(0, min(65535, int(value)))
        elif sigtype == "s":
            value = str(value)
        else:
            return
        self.event_queue.put(("out", sigtype, int(join), value))

    def press(self, join):
        self.event_queue.put(("out", "db", int(join), 1))

    def release(self, join):
        self.event_queue.put(("out", "db", int(join), 0))

    def pulse(self, join):
        self.event_queue.put(("out", "db", int(join), 1))
        self.event_queue.put(("out", "db", int(join), 0))

    def update_request(self):
        if self.connected:
            self.tx_queue.put(CIP_UPDATE_REQ)
            self._log("Update Request gesendet")
        else:
            self._log("Update Request ignoriert - nicht online")

    def _log(self, text, raw=False):
        if self.log_cb:
            self.log_cb("[CIP] " + text, raw)

    def _set_link(self, state):
        if state != self._link:
            self._link = state
            if self.link_cb:
                self.link_cb(state)

    def _alive(self, gen):
        return self._run and gen == getattr(self, "_gen", 0)

    def _connection_loop(self, gen=0):
        warned = False
        while self._alive(gen):
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                s.settimeout(self.timeout)
                s.connect((self.host, self.port))
            except OSError as e:
                try:
                    s.close()
                except OSError:
                    pass
                if not warned:
                    self._log("Verbinde zu %s:%d - noch kein Erfolg (%s)"
                              % (self.host, self.port, e))
                    warned = True
                self._set_link(False)
                time.sleep(1)
                continue
            if not self._alive(gen):          # inzwischen gestoppt/neu gestartet
                s.close()
                break
            warned = False
            self._rxbuf = b""
            self._restart = False
            self.socket = s
            self._sock_ready = True
            self._log("TCP verbunden mit %s:%d - warte auf CIP-Registrierung (Typ 0F)"
                      % (self.host, self.port))
            waited = 0.0
            hinted = False
            while self._alive(gen) and not self._restart:
                time.sleep(0.2)
                if not self.connected:
                    waited += 0.2
                    if waited >= 4 and not hinted:
                        hinted = True
                        self._log("WARNUNG: TCP steht, aber keine CIP-Registrierung. "
                                  "Falscher Port? CIP am Prozessor aus? Programm/IP-ID?")
            if self.socket is s:
                self._sock_ready = False
                self.connected = False
                self._set_link(False)
            try:
                s.close()
            except OSError:
                pass
            if self._alive(gen):
                self._log("Verbindung verloren - neuer Versuch in 1 s")

    def _send_loop(self, gen=0):
        t_hb = 0.0
        t_btn = 0.0
        while self._alive(gen):
            while not self.tx_queue.empty():
                tx = self.tx_queue.get()
                s = self.socket
                if not self._restart and self._sock_ready and s:
                    try:
                        s.sendall(tx)
                        self._log("TX <%s>" % _binascii.hexlify(tx).decode(), raw=True)
                    except OSError as e:
                        if self._alive(gen):
                            self._log("TX-Fehler: %s -> Reconnect" % e)
                        self._req_restart(gen, s)
                    t_hb = 0.0
            time.sleep(0.01)
            if self.connected and not self._restart:
                t_hb += 0.01
                if t_hb >= 15:
                    self.tx_queue.put(CIP_HEARTBEAT)
                    t_hb = 0.0
                t_btn += 0.01
                if t_btn >= 0.50 and self.buttons_pressed:
                    with self.btn_lock:
                        for j, frame in list(self.buttons_pressed.items()):
                            self.tx_queue.put(frame)
                    t_btn = 0.0

    def _recv_loop(self, gen=0):
        while self._alive(gen):
            s = self.socket
            if self._restart or not self._sock_ready or not s:
                time.sleep(0.1)
                continue
            try:
                rx = s.recv(4096)
            except socket.timeout:
                continue
            except OSError as e:
                if self._alive(gen) and s is self.socket:
                    self._log("RX-Fehler: %s -> Reconnect" % e)
                self._req_restart(gen, s)
                time.sleep(0.05)
                continue
            if not rx:
                if self._alive(gen) and s is self.socket:
                    self._log("Gegenstelle hat geschlossen -> Reconnect")
                self._req_restart(gen, s)
                time.sleep(0.05)
                continue
            self._log("RX <%s>" % _binascii.hexlify(rx).decode(), raw=True)
            # v1.8.0: Pakete ueber TCP-Segmentgrenzen zusammensetzen
            buf = self._rxbuf + rx
            pos = 0
            n = len(buf)
            while n - pos >= 3:
                plen = (buf[pos + 1] << 8) + buf[pos + 2]
                pkt_len = plen + 3
                if (n - pos) < pkt_len:
                    break
                ptype = buf[pos]
                payload = buf[pos + 3:pos + 3 + plen]
                try:
                    self._process(ptype, payload)
                except Exception as exc:
                    self._log("RX-Paket Typ 0x%02x nicht auswertbar: %s" % (ptype, exc), raw=True)
                pos += pkt_len
            self._rxbuf = buf[pos:]
            if len(self._rxbuf) > 65536:
                self._rxbuf = b""

    def _process(self, ptype, payload):
        if ptype in (0x0D, 0x0E):
            self._log("RX Heartbeat", raw=True)
            return
        if ptype == 0x0F:
            self._log("RX Typ 0F Registrierungsaufforderung -> sende IP-ID-Registrierung")
            tx = b"\x01\x00\x0b\x00\x00\x00\x00\x00" + self.ipid + b"\x40\xff\xff\xf1\x01"
            self.tx_queue.put(tx)
            return
        if ptype == 0x02:
            ipid_s = _binascii.hexlify(self.ipid).decode()
            if payload == b"\x00\x00\x00\x1f":
                self._log("RX Typ 02: IP-ID 0x%s REGISTRIERT -> Update Request" % ipid_s)
                self.tx_queue.put(CIP_UPDATE_REQ)
            elif payload == b"\xff\xff\x02":
                self._log("RX Typ 02: FEHLER - IP-ID 0x%s existiert NICHT im Programm. "
                          "Im SIMPL-Programm Panel/XPanel unter dieser IP-ID anlegen, "
                          "F12, laden." % ipid_s)
            else:
                self._log("RX Typ 02: unerwartete Antwort <%s>"
                          % _binascii.hexlify(payload).decode())
            return
        if ptype == 0x03:
            self._log("RX Typ 03: Steuersystem-Trennung -> Reconnect")
            self._restart = True
            return
        if ptype == 0x12:
            join = ((payload[5] << 8) | payload[6]) + 1
            value = payload[8:].decode("latin-1")     # v1.9.3: wie beim Senden (Umlaute)
            self._log("RX Serial-Join %d = '%s'" % (join, value))
            self.event_queue.put(("in", "s", join, value))
            return
        if ptype == 0x05:
            datatype = payload[3]
            if datatype == 0x00:
                join = (((payload[5] & 0x7F) << 8) | payload[4]) + 1
                state = ((payload[5] & 0x80) >> 7) ^ 0x01
                self._log("RX Digital-Join %d = %d" % (join, state))
                self.event_queue.put(("in", "d", join, state))
            elif datatype == 0x14:
                join = ((payload[4] << 8) | payload[5]) + 1
                value = (payload[6] << 8) + payload[7]
                self._log("RX Analog-Join %d = %d" % (join, value))
                self.event_queue.put(("in", "a", join, value))
            elif datatype == 0x03:
                urt = payload[4]
                if urt == 0x1C:
                    self._log("RX End-of-Query -> EOQ-Ack, Panel ONLINE")
                    self.tx_queue.put(CIP_EOQ_ACK)
                    self.tx_queue.put(CIP_HEARTBEAT)
                    self.connected = True
                    self._set_link(True)
                    for st in ("d", "a", "s"):
                        for j, v in list(self.join["out"][st].items()):
                            self.set(st, j, v)
                else:
                    self._log("RX Update-Request Typ 0x%02x" % urt, raw=True)
            elif datatype == 0x08:
                self._log("RX Datum/Uhrzeit", raw=True)
            else:
                self._log("RX Typ 05 unbekannter Datentyp 0x%02x" % datatype, raw=True)
            return
        self._log("RX unbekannter Typ 0x%02x <%s>"
                  % (ptype, _binascii.hexlify(payload).decode()), raw=True)

    def _event_loop(self, gen=0):
        while self._alive(gen):
            try:
                item = self.event_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            try:
                self._event_one(*item)
            except Exception as exc:
                self._log("Event-Fehler: %s" % exc)

    def _event_one(self, direction, sigtype, join, value):
        base = sigtype[0]
        self.join[direction][base][join] = value
        if direction == "in":
            if self.join_cb:
                self.join_cb(base, join, value)
            return
        tx = bytearray(CIP_TX[sigtype])
        cip_join = join - 1
        if base == "d":
            packed = (cip_join // 256) + ((cip_join % 256) * 256)
            if value == 0:
                packed |= 0x80
            tx += packed.to_bytes(2, "big")
            if sigtype == "db":
                with self.btn_lock:
                    # v1.9.3: nur online halten - offline verworfene Tasten nicht spaeter wiederholen
                    if value == 1 and self.connected and not self._restart:
                        self.buttons_pressed[join] = bytes(tx)
                    else:
                        self.buttons_pressed.pop(join, None)
        elif base == "a":
            tx += cip_join.to_bytes(2, "big")
            tx += int(value).to_bytes(2, "big")
        elif base == "s":
            # v1.8.0: Umlaute als Latin-1, max. 240 Zeichen (Laengenbyte)
            data = str(value).encode("latin-1", "replace")[:240]
            tx[2] = 8 + len(data)
            tx[6] = 4 + len(data)
            tx += cip_join.to_bytes(2, "big")
            tx += b"\x03"
            tx += data
        if self.connected and not self._restart:
            self._log("OUT %s-Join %d = %s" % (base, join, value))
            self.tx_queue.put(bytes(tx))
        else:
            self._log("OUT %s-Join %d = %s VERWORFEN (Panel nicht online)"
                      % (base, join, value))


class RemoteServer:
    """ASCII-TCP-Server: Q-SYS steuert den Panel-Emulator."""

    def __init__(self, cmd_cb=None, log_cb=None, conn_cb=None):
        self.cmd_cb = cmd_cb
        self.log_cb = log_cb
        self.conn_cb = conn_cb
        self.host = TP_DEF_API_HOST
        self.port = TP_DEF_API_PORT
        self._srv = None
        self._run = False
        self._clients = []
        self._lock = threading.Lock()

    def configure(self, host, port):
        self.host = host
        self.port = int(port)

    def start(self):
        if self._run:
            return
        self._run = True
        threading.Thread(target=self._accept_loop, name="API-Accept", daemon=True).start()

    def stop(self):
        self._run = False
        with self._lock:
            for c in list(self._clients):
                try:
                    c.close()
                except OSError:
                    pass
            self._clients.clear()
        try:
            if self._srv:
                self._srv.close()
        except OSError:
            pass
        self._log("API gestoppt")
        self._notify()

    def is_running(self):
        return self._run

    def client_count(self):
        with self._lock:
            return len(self._clients)

    def broadcast(self, line):
        data = (line + "\n").encode("ascii", "replace")
        with self._lock:
            n = len(self._clients)
            for c in list(self._clients):
                try:
                    c.sendall(data)
                except OSError:
                    try:
                        c.close()
                    except OSError:
                        pass
                    self._clients.remove(c)
        if n == 0:
            self._log("-> '%s' aber KEIN Q-SYS verbunden" % line, raw=True)
        else:
            self._log("-> '%s' an %d Client(s)" % (line, n), raw=True)
        self._notify()

    def _notify(self):
        if self.conn_cb:
            self.conn_cb(self.client_count())

    def _log(self, text, raw=False):
        if self.log_cb:
            self.log_cb("[API] " + text, raw)

    def _accept_loop(self):
        try:
            self._srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self._srv.bind((self.host, self.port))
            self._srv.listen(5)
            self._srv.settimeout(1.0)
            self._log("laeuft auf %s:%d - warte auf Q-SYS" % (self.host, self.port))
        except OSError as e:
            self._log("BIND-FEHLER auf %s:%d -> %s. Port belegt? Anderer Host? "
                      "Firewall?" % (self.host, self.port, e))
            self._run = False
            self._notify()
            return
        while self._run:
            try:
                conn, addr = self._srv.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            with self._lock:
                self._clients.append(conn)
            self._log("Q-SYS VERBUNDEN: %s:%d" % (addr[0], addr[1]))
            self._notify()
            threading.Thread(target=self._client_loop, args=(conn, addr),
                             name="API-Client", daemon=True).start()

    def _client_loop(self, conn, addr):
        buf = b""
        conn.settimeout(1.0)
        while self._run:
            try:
                data = conn.recv(1024)
            except socket.timeout:
                continue
            except OSError:
                break
            if not data:
                break
            buf += data
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                text = line.decode("ascii", "replace").strip("\r").strip()
                if text and self.cmd_cb:
                    self.cmd_cb(text, conn)
        with self._lock:
            if conn in self._clients:
                self._clients.remove(conn)
        try:
            conn.close()
        except OSError:
            pass
        self._log("Q-SYS getrennt: %s:%d" % (addr[0], addr[1]))
        self._notify()


# Farbpalette (dunkles TSW-Panel)
TP_UC = {
    "screen": "#0d131b", "group": "#121821", "line": "#243040",
    "txt": "#dfe8f2", "dim": "#7d8ea3", "btn": "#1b2431",
    "on": "#30D158", "off": "#3a4453", "on_txt": "#04121a",
}


class RelayToggle(tk.Frame):
    """Grosse Toggle-Taste fuer ein Relais. Klick -> Callback; Lampe folgt Zustand."""

    def __init__(self, master, index, on_click):
        super().__init__(master, bg=TP_UC["btn"], highlightthickness=1,
                         highlightbackground=TP_UC["line"], bd=0, cursor="hand2")
        self.index = index
        self.on_click = on_click
        self.state = False
        pad = tk.Frame(self, bg=TP_UC["btn"])
        pad.pack(fill="both", expand=True, padx=14, pady=12)
        self._pad = pad
        self.l_name = tk.Label(pad, text="Relais %d" % index, bg=TP_UC["btn"],
                               fg=TP_UC["txt"], font=("Segoe UI", 13, "bold"))
        self.l_name.pack(anchor="w")
        self.l_state = tk.Label(pad, text="AUS", bg=TP_UC["btn"], fg=TP_UC["dim"],
                                font=("Segoe UI", 11, "bold"))
        self.l_state.pack(anchor="w")
        self.l_join = tk.Label(pad, text="D%d" % index, bg=TP_UC["btn"],
                               fg=TP_UC["dim"], font=("Consolas", 8))
        self.l_join.pack(anchor="e")
        for w in (self, pad, self.l_name, self.l_state, self.l_join):
            w.bind("<Button-1>", lambda e: self.on_click(self.index))
        self._paint()

    def set_state(self, on):
        self.state = bool(on)
        self._paint()

    def _paint(self):
        if self.state:
            bg, fg, st = TP_UC["on"], TP_UC["on_txt"], "EIN"
            edge = TP_UC["on"]
        else:
            bg, fg, st = TP_UC["btn"], TP_UC["txt"], "AUS"
            edge = TP_UC["line"]
        self.config(bg=bg, highlightbackground=edge)
        self._pad.config(bg=bg)
        self.l_name.config(bg=bg, fg=fg)
        self.l_state.config(bg=bg, fg=(TP_UC["on_txt"] if self.state else TP_UC["dim"]), text=st)
        self.l_join.config(bg=bg, fg=(TP_UC["on_txt"] if self.state else TP_UC["dim"]))


def tp_config_path():
    return os.path.join(_base_dir(), "touchpanel_config.json")


def tp_load_config():
    try:
        with open(tp_config_path(), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def tp_save_config(cfg):
    try:
        with open(tp_config_path(), "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


class TouchpanelModule(ttk.Frame):
    """Layer: TSW-770 Emulator mit neuem UCI aus 8 Relais-Togglern.
    Toggle-Press-Join i (Panel->CP3), Relais-Lampe folgt Feedback-Join i (CP3->Panel)."""

    def __init__(self, parent):
        super().__init__(parent)
        self.cfg = tp_load_config()
        self.ui_q = queue.Queue()
        self.relays = []
        self._tree_index = {}
        self.cip = CIPPanel(log_cb=self._cip_log, link_cb=self._cip_link,
                            join_cb=self._cip_join)
        self.api = RemoteServer(cmd_cb=self._api_cmd, log_cb=self._api_log,
                                conn_cb=self._api_conn)
        self._build()
        self.after(50, self._pump)
        if self.api_auto.get():
            self._toggle_api(start=True)

    # ---- UI ----
    def _build(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=6, pady=6)
        self.tab_panel = ttk.Frame(nb)
        self.tab_conn = ttk.Frame(nb)
        self.tab_join = ttk.Frame(nb)
        self.tab_log = ttk.Frame(nb)
        nb.add(self.tab_panel, text="Relais-Panel")
        nb.add(self.tab_conn, text="Verbindung")
        nb.add(self.tab_join, text="Joins / Test")
        nb.add(self.tab_log, text="Log")
        self.dbg = tk.BooleanVar(value=self.cfg.get("debug", True))
        self.local_prev = tk.BooleanVar(value=self.cfg.get("local_preview", True))
        self._build_panel_tab()
        self._build_conn_tab()
        self._build_join_tab()
        self._build_log_tab()
        self.status = tk.StringVar(value="Bereit")
        ttk.Label(self, textvariable=self.status, relief="sunken",
                  anchor="w").pack(fill="x", side="bottom")

    def _build_panel_tab(self):
        f = self.tab_panel
        bar = ttk.Frame(f)
        bar.pack(fill="x", padx=10, pady=(8, 4))
        ttk.Label(bar, text="TSW-770  -  8 Relais (Toggle je Relais)").pack(side="left")
        ttk.Checkbutton(bar, text="Lokale Vorschau (ohne CP3)",
                        variable=self.local_prev).pack(side="right", padx=8)
        ttk.Button(bar, text="Alle AUS", command=lambda: self._all_relays(False)).pack(side="right", padx=4)
        ttk.Button(bar, text="Alle EIN", command=lambda: self._all_relays(True)).pack(side="right", padx=4)

        # v1.7.0: Szenen-Presets (Relais-Kombinationen)
        self.scenes = dict(self.cfg.get("scenes", {}))
        sbar = ttk.Frame(f)
        sbar.pack(fill="x", padx=10, pady=(0, 4))
        ttk.Label(sbar, text="Szene:").pack(side="left")
        self.scene_name = tk.StringVar()
        self.cmb_scene = ttk.Combobox(sbar, textvariable=self.scene_name, width=22,
                                      values=sorted(self.scenes.keys()))
        self.cmb_scene.pack(side="left", padx=4)
        ttk.Button(sbar, text="Aktuellen Zustand speichern",
                   command=self._scene_save).pack(side="left", padx=4)
        ttk.Button(sbar, text="Abrufen", style="Accent.TButton",
                   command=self._scene_recall).pack(side="left", padx=4)
        ttk.Button(sbar, text="Loeschen", command=self._scene_delete).pack(side="left", padx=4)

        bezel = tk.Frame(f, bg="#05070a")
        bezel.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        screen = tk.Frame(bezel, bg=TP_UC["screen"])
        screen.pack(fill="both", expand=True, padx=10, pady=10)
        head = tk.Frame(screen, bg="#101722")
        head.pack(fill="x")
        tk.Label(head, text="Relais-Steuerung", bg="#101722", fg=TP_UC["txt"],
                 font=("Segoe UI", 15, "bold")).pack(side="left", padx=18, pady=12)
        pill = tk.Frame(head, bg="#0e1620", highlightthickness=1,
                        highlightbackground=TP_UC["line"])
        pill.pack(side="right", padx=18, pady=10)
        self._pill_dot = tk.Canvas(pill, width=13, height=13, bg="#0e1620", highlightthickness=0)
        self._pill_dot.pack(side="left", padx=(10, 6), pady=7)
        self._pill_txt = tk.Label(pill, text="OFFLINE", bg="#0e1620", fg=TP_UC["dim"],
                                  font=("Segoe UI", 10, "bold"))
        self._pill_txt.pack(side="left", padx=(0, 12))
        self._set_pill(False)

        grid = tk.Frame(screen, bg=TP_UC["screen"])
        grid.pack(fill="both", expand=True, padx=16, pady=16)
        cols = 4
        for c in range(cols):
            grid.columnconfigure(c, weight=1, uniform="rel")
        for r in range(2):
            grid.rowconfigure(r, weight=1)
        self.relays = []
        for i in range(1, TP_NREL + 1):
            rt = RelayToggle(grid, i, self._relay_click)
            rt.grid(row=(i - 1) // cols, column=(i - 1) % cols, sticky="nsew", padx=6, pady=6)
            self.relays.append(rt)

    def _build_conn_tab(self):
        f = self.tab_conn
        lf = ttk.LabelFrame(f, text="CIP - Anbindung an Steuersystem (CP3)")
        lf.pack(fill="x", padx=10, pady=10)
        ttk.Label(lf, text="Prozessor-IP:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.e_host = ttk.Entry(lf, width=18)
        self.e_host.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        self.e_host.insert(0, self.cfg.get("host", TP_DEF_HOST))
        ttk.Label(lf, text="CIP-Port:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
        self.e_port = ttk.Entry(lf, width=8)
        self.e_port.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        self.e_port.insert(0, str(self.cfg.get("cip_port", TP_DEF_CIP_PORT)))
        ttk.Label(lf, text="IP-ID (hex):").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.e_ipid = ttk.Entry(lf, width=8)
        self.e_ipid.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        self.e_ipid.insert(0, self.cfg.get("ipid", TP_DEF_IPID))
        self.led_cip = tk.Canvas(lf, width=18, height=18, highlightthickness=0)
        self.led_cip.grid(row=1, column=2, sticky="e", padx=5)
        self._dot(self.led_cip, "grey")
        self.lbl_cip = ttk.Label(lf, text="offline")
        self.lbl_cip.grid(row=1, column=3, sticky="w")
        self.btn_cip = ttk.Button(lf, text="Verbinden", command=self._toggle_cip)
        self.btn_cip.grid(row=0, column=4, rowspan=2, padx=10, pady=5, sticky="ns")

        lf2 = ttk.LabelFrame(f, text="Remote-API - Steuerung durch Q-SYS")
        lf2.pack(fill="x", padx=10, pady=10)
        ttk.Label(lf2, text="Bind-Host:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.e_ahost = ttk.Entry(lf2, width=18)
        self.e_ahost.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        self.e_ahost.insert(0, self.cfg.get("api_host", TP_DEF_API_HOST))
        ttk.Label(lf2, text="Port:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
        self.e_aport = ttk.Entry(lf2, width=8)
        self.e_aport.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        self.e_aport.insert(0, str(self.cfg.get("api_port", TP_DEF_API_PORT)))
        self.api_auto = tk.BooleanVar(value=self.cfg.get("api_auto", False))
        ttk.Checkbutton(lf2, text="beim Start automatisch",
                        variable=self.api_auto).grid(row=1, column=1, sticky="w", padx=5)
        self.led_api = tk.Canvas(lf2, width=18, height=18, highlightthickness=0)
        self.led_api.grid(row=1, column=2, sticky="e", padx=5)
        self._dot(self.led_api, "grey")
        self.lbl_api = ttk.Label(lf2, text="gestoppt")
        self.lbl_api.grid(row=1, column=3, sticky="w")
        self.btn_api = ttk.Button(lf2, text="API starten", command=self._toggle_api)
        self.btn_api.grid(row=0, column=4, rowspan=2, padx=10, pady=5, sticky="ns")
        self._aw = watch_addr(self, [self.e_host, self.e_port], self.addr_reload, [self.e_ipid],
                              name="Touchpanel")
        self._aw_api = watch_addr(self, [self.e_ahost, self.e_aport], self.api_reload,
                                  name="Remote-API")

        info = ("Relais-Joins: Toggle i sendet Digital-Press auf Join i (Panel -> CP3); "
                "die Relais-Lampe folgt dem Feedback-Join i (CP3 -> Panel).\n"
                "Ablauf: 1) im Crestron-Programm TSW-770/XPanel unter der IP-ID anlegen, "
                "F12, laden.  2) CIP verbinden -> LED gruen.  3) Q-SYS auf Bind-Host/Port "
                "verbinden.  Ohne CP3: 'Lokale Vorschau' im Relais-Panel.")
        ttk.Label(f, text=info, justify="left", foreground="#555").pack(anchor="w", padx=12, pady=4)

    def _build_join_tab(self):
        f = self.tab_join
        left = ttk.LabelFrame(f, text="Panel-Joins senden (Panel -> Prozessor)")
        left.pack(side="left", fill="y", padx=10, pady=10)
        ttk.Label(left, text="Digital-Join:").grid(row=0, column=0, sticky="e", padx=4, pady=6)
        self.e_dj = ttk.Entry(left, width=7)
        self.e_dj.insert(0, "1")
        self.e_dj.grid(row=0, column=1, padx=4)
        ttk.Button(left, text="Press", width=7, command=lambda: self._drive("H")).grid(row=0, column=2, padx=2)
        ttk.Button(left, text="Release", width=7, command=lambda: self._drive("R")).grid(row=0, column=3, padx=2)
        ttk.Button(left, text="Pulse", width=7, command=lambda: self._drive("P")).grid(row=1, column=2, padx=2, pady=2)
        ttk.Button(left, text="High", width=7, command=lambda: self._drive("D1")).grid(row=1, column=3, padx=2)
        ttk.Button(left, text="Low", width=7, command=lambda: self._drive("D0")).grid(row=2, column=3, padx=2)
        ttk.Separator(left, orient="horizontal").grid(row=3, column=0, columnspan=4, sticky="ew", pady=8)
        ttk.Label(left, text="Analog-Join:").grid(row=4, column=0, sticky="e", padx=4, pady=6)
        self.e_aj = ttk.Entry(left, width=7)
        self.e_aj.insert(0, "1")
        self.e_aj.grid(row=4, column=1, padx=4)
        ttk.Label(left, text="Wert:").grid(row=4, column=2, sticky="e")
        self.e_av = ttk.Entry(left, width=8)
        self.e_av.insert(0, "32768")
        self.e_av.grid(row=4, column=3, padx=4)
        ttk.Button(left, text="Analog setzen", command=lambda: self._drive("A")).grid(
            row=5, column=2, columnspan=2, padx=2, pady=2, sticky="ew")
        ttk.Separator(left, orient="horizontal").grid(row=6, column=0, columnspan=4, sticky="ew", pady=8)
        ttk.Label(left, text="Serial-Join:").grid(row=7, column=0, sticky="e", padx=4, pady=6)
        self.e_sj = ttk.Entry(left, width=7)
        self.e_sj.insert(0, "1")
        self.e_sj.grid(row=7, column=1, padx=4)
        ttk.Label(left, text="Text:").grid(row=8, column=0, sticky="e", padx=4)
        self.e_sv = ttk.Entry(left, width=22)
        self.e_sv.insert(0, "Hallo Crestron")
        self.e_sv.grid(row=8, column=1, columnspan=3, padx=4, sticky="ew")
        ttk.Button(left, text="Serial setzen", command=lambda: self._drive("S")).grid(
            row=9, column=1, columnspan=3, padx=4, pady=2, sticky="ew")
        ttk.Button(left, text="Update Request (Resync)",
                   command=lambda: self.cip.update_request()).grid(
                       row=10, column=0, columnspan=4, padx=4, pady=10, sticky="ew")

        right = ttk.LabelFrame(f, text="Feedback vom Prozessor (Prozessor -> Panel)")
        right.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        cols = ("typ", "join", "wert")
        self.tree = ttk.Treeview(right, columns=cols, show="headings", height=16)
        for c, w in (("typ", 70), ("join", 70), ("wert", 180)):
            self.tree.heading(c, text=c.upper())
            self.tree.column(c, width=w, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)
        ttk.Button(right, text="Monitor leeren",
                   command=lambda: (self.tree.delete(*self.tree.get_children()),
                                    self._tree_index.clear())).pack(pady=4)

    def _build_log_tab(self):
        f = self.tab_log
        top = ttk.Frame(f)
        top.pack(fill="x", padx=8, pady=4)
        ttk.Checkbutton(top, text="Debug-Detail (Hex/Heartbeat)", variable=self.dbg).pack(side="left")
        ttk.Button(top, text="Leeren", command=lambda: self.txt_log.delete("1.0", "end")).pack(side="right")
        self.txt_log = ScrolledText(f, height=20, font=("Consolas", 9))
        self.txt_log.pack(fill="both", expand=True, padx=8, pady=4)

    def _dot(self, canvas, color):
        canvas.delete("all")
        canvas.create_oval(2, 2, 16, 16, fill=color, outline="#333")

    # ---- Relais ----
    def _relay_click(self, i):
        # Toggle: Press-Join i an den CP3 pulsen (Prozessor toggelt das Relais)
        self._log("Relais %d angetippt -> Pulse Join %d" % (i, i))
        self.cip.pulse(i)
        if self.local_prev.get():
            rt = self.relays[i - 1]
            rt.set_state(not rt.state)

    def _all_relays(self, on):
        # In Lokal-Vorschau alle Lampen setzen; sonst je Relais einen Puls senden.
        if self.local_prev.get():
            for rt in self.relays:
                rt.set_state(on)
        else:
            for i in range(1, TP_NREL + 1):
                self.cip.pulse(i)

    # ---- Szenen-Presets ----
    #  Die Relais sind Toggle-Joins (Puls -> CP3 toggelt). Eine Szene setzt
    #  daher nur die Relais, deren aktueller Feedback-Zustand vom Soll abweicht.
    def _scene_save(self):
        name = self.scene_name.get().strip()
        if not name:
            messagebox.showwarning(APP_NAME, "Bitte einen Szenen-Namen eingeben.")
            return
        self.scenes[name] = [bool(rt.state) for rt in self.relays]
        self.cmb_scene["values"] = sorted(self.scenes.keys())
        self.save_state()
        self._log("Szene '%s' gespeichert: %s" % (
            name, " ".join("1" if s else "0" for s in self.scenes[name])))

    def _scene_recall(self):
        name = self.scene_name.get().strip()
        want = self.scenes.get(name)
        if not want:
            messagebox.showwarning(APP_NAME, "Szene '%s' nicht gefunden." % name)
            return
        changed = 0
        for i, rt in enumerate(self.relays, start=1):
            if i > len(want):
                break
            if bool(rt.state) != bool(want[i - 1]):
                changed += 1
                if self.local_prev.get():
                    rt.set_state(bool(want[i - 1]))
                else:
                    self.cip.pulse(i)
        self._log("Szene '%s' abgerufen - %d Relais umgeschaltet." % (name, changed))
        self.status.set("Szene '%s': %d Relais geschaltet" % (name, changed))

    def _scene_delete(self):
        name = self.scene_name.get().strip()
        if name in self.scenes:
            del self.scenes[name]
            self.cmb_scene["values"] = sorted(self.scenes.keys())
            self.save_state()
            self._log("Szene '%s' geloescht." % name)

    def _set_pill(self, online):
        self._pill_dot.delete("all")
        self._pill_dot.create_oval(2, 2, 11, 11,
                                   fill=(TP_UC["on"] if online else TP_UC["off"]), outline="")
        self._pill_txt.config(text=("ONLINE" if online else "OFFLINE"),
                              fg=(TP_UC["txt"] if online else TP_UC["dim"]))

    # ---- Logging / Marshalling ----
    def _log(self, text):
        ts = time.strftime("%H:%M:%S")
        try:
            self.txt_log.insert("end", "[%s] %s\n" % (ts, text))
            self.txt_log.see("end")
        except Exception:
            pass

    def _cip_log(self, text, raw=False):
        self.ui_q.put(("log", text, raw))

    def _cip_link(self, state):
        self.ui_q.put(("link", state, None))

    def _cip_join(self, sigtype, join, value):
        self.ui_q.put(("join", sigtype, join, value))

    def _api_log(self, text, raw=False):
        self.ui_q.put(("log", text, raw))

    def _api_conn(self, count):
        self.ui_q.put(("apiconn", count, None))

    def _pump(self):
        # v1.8.0: ein fehlerhaftes Element darf die Queue nicht stoppen
        while True:
            try:
                item = self.ui_q.get_nowait()
            except queue.Empty:
                break
            try:
                self._pump_one(item)
            except Exception as exc:
                print("[UI] Callback-Fehler in TouchpanelModule: %s" % exc)
        self.after(50, self._pump)

    def _pump_one(self, item):
        kind = item[0]
        if kind == "log":
            _, text, raw = item
            if (not raw) or self.dbg.get():
                self._log(text)
        elif kind == "link":
            self._update_cip_led(item[1])
            self.api.broadcast("LINK %d" % (1 if item[1] else 0))
        elif kind == "join":
            _, sigtype, join, value = item
            self._update_monitor(sigtype, join, value)
            self._forward_feedback(sigtype, join, value)
            self._update_relay_fb(sigtype, join, value)
        elif kind == "apiconn":
            self._update_api_led(item[1])

    def _update_relay_fb(self, sigtype, join, value):
        # Relais-Lampe folgt Feedback-Join i (Prozessor -> Panel)
        if sigtype == "d" and 1 <= join <= TP_NREL:
            self.relays[join - 1].set_state(bool(int(value)))

    def _forward_feedback(self, sigtype, join, value):
        if sigtype == "d":
            self.api.broadcast("FD %d %d" % (join, int(value)))
        elif sigtype == "a":
            self.api.broadcast("FA %d %d" % (join, int(value)))
        elif sigtype == "s":
            self.api.broadcast("FS %d %s" % (join, value))

    def _update_monitor(self, sigtype, join, value):
        key = "%s%d" % (sigtype, join)
        text = str(value)
        if key in self._tree_index and self.tree.exists(self._tree_index[key]):
            self.tree.item(self._tree_index[key], values=(sigtype.upper(), join, text))
        else:
            iid = self.tree.insert("", "end", values=(sigtype.upper(), join, text))
            self._tree_index[key] = iid

    def _update_cip_led(self, online):
        self._dot(self.led_cip, "#30D158" if online else "#ff4136")
        self.lbl_cip.config(text="online (registriert)" if online else "offline")
        self.status.set("CIP: " + ("online" if online else "offline"))
        self._set_pill(online)
        if not online:
            for rt in self.relays:
                rt.set_state(False)

    def _update_api_led(self, count):
        if not self.api.is_running():
            self._dot(self.led_api, "grey")
            self.lbl_api.config(text="gestoppt")
        elif count > 0:
            self._dot(self.led_api, "#30D158")
            self.lbl_api.config(text="%d Client(s)" % count)
        else:
            self._dot(self.led_api, "#ffdc00")
            self.lbl_api.config(text="wartet")

    # ---- Aktionen ----
    # v1.11.0: neue Prozessor-Adresse sofort uebernehmen (CIP neu verbinden)
    def addr_reload(self):
        h = addr_clean(self.e_host.get())
        if h != self.e_host.get().strip():
            self.e_host.delete(0, "end")
            self.e_host.insert(0, h)
        self.save_state()
        if self.cip.is_running():
            self.cip.stop()
            self.btn_cip.config(text="Verbinden")
            self._update_cip_led(False)
        if h:
            studio_toast("Touchpanel: CIP verbindet mit %s ..." % h)
            self._toggle_cip()
        studio_recheck(self, 2500)

    def api_reload(self):
        self.save_state()
        if self.api.is_running():
            self.api.stop()
            self.btn_api.config(text="API starten")
            self._update_api_led(0)
            self._toggle_api(start=True)
            studio_toast("Remote-API lauscht jetzt auf %s:%s" % (self.e_ahost.get().strip(),
                                                                 self.e_aport.get().strip()), "ok")
        else:
            studio_toast("Remote-API: Adresse gespeichert (gilt beim n\u00e4chsten Start der API)")

    def status_targets(self):
        h = addr_clean(self.e_host.get())
        return [(h, port_of(self.e_port.get(), TP_DEF_CIP_PORT))] if h else []

    def _toggle_cip(self):
        self._aw.sync()
        if self.cip.is_running():
            self.cip.stop()
            self.btn_cip.config(text="Verbinden")
            self._update_cip_led(False)
        else:
            try:
                self.cip.configure(self.e_host.get().strip(), self.e_port.get().strip(),
                                   self.e_ipid.get().strip())
            except ValueError:
                self.status.set("Ungueltige CIP-Parameter")
                return
            self.cip.start()
            self.btn_cip.config(text="Trennen")

    def _toggle_api(self, start=None):
        if getattr(self, "_aw_api", None) is not None:
            self._aw_api.sync()
        running = self.api.is_running()
        if running and start is not True:
            self.api.stop()
            self.btn_api.config(text="API starten")
            self._update_api_led(0)
        elif not running:
            self.api.configure(self.e_ahost.get().strip(), self.e_aport.get().strip())
            self.api.start()
            self.btn_api.config(text="API stoppen")
            self._update_api_led(0)

    def _drive(self, op):
        try:
            if op in ("H", "R", "P", "D1", "D0"):
                j = int(self.e_dj.get())
                if op == "H":
                    self.cip.press(j)
                elif op == "R":
                    self.cip.release(j)
                elif op == "P":
                    self.cip.pulse(j)
                elif op == "D1":
                    self.cip.set("d", j, 1)
                elif op == "D0":
                    self.cip.set("d", j, 0)
            elif op == "A":
                self.cip.set("a", int(self.e_aj.get()), int(self.e_av.get()))
            elif op == "S":
                self.cip.set("s", int(self.e_sj.get()), self.e_sv.get())
        except ValueError:
            self.status.set("Ungueltiger Join/Wert")

    def _api_cmd(self, line, conn):
        self.ui_q.put(("log", "[API] RX-Befehl <%s>" % line, True))
        parts = line.split(" ", 2)
        cmd = parts[0].upper()
        try:
            if cmd == "PING":
                conn.sendall(b"PONG\n")
            elif cmd == "U":
                self.cip.update_request()
            elif cmd == "D" and len(parts) >= 3:
                self.cip.set("d", int(parts[1]), int(parts[2]))
            elif cmd == "P" and len(parts) >= 2:
                self.cip.pulse(int(parts[1]))
            elif cmd == "H" and len(parts) >= 2:
                self.cip.press(int(parts[1]))
            elif cmd == "R" and len(parts) >= 2:
                self.cip.release(int(parts[1]))
            elif cmd == "A" and len(parts) >= 3:
                self.cip.set("a", int(parts[1]), int(parts[2]))
            elif cmd == "S" and len(parts) >= 3:
                self.cip.set("s", int(parts[1]), parts[2])
            else:
                self.ui_q.put(("log", "[API] unbekannter/unvollstaendiger Befehl <%s>" % line, False))
        except (ValueError, IndexError):
            self.ui_q.put(("log", "[API] Parameterfehler <%s>" % line, False))

    def save_state(self):
        try:
            # v1.8.0: vorhandene Keys erhalten (update statt Neuaufbau)
            if not isinstance(getattr(self, "cfg", None), dict):
                self.cfg = {}
            self.cfg.update({
                "host": self.e_host.get().strip(),
                "cip_port": int(self.e_port.get()) if self.e_port.get().isdigit() else TP_DEF_CIP_PORT,
                "ipid": self.e_ipid.get().strip(),
                "api_host": self.e_ahost.get().strip(),
                "api_port": int(self.e_aport.get()) if self.e_aport.get().isdigit() else TP_DEF_API_PORT,
                "api_auto": bool(self.api_auto.get()),
                "local_preview": bool(self.local_prev.get()),
                "debug": bool(self.dbg.get()),
                "scenes": getattr(self, "scenes", {}),
            })
            tp_save_config(self.cfg)
        except Exception:
            pass

    def shutdown(self):
        self.save_state()
        try:
            self.cip.stop()
        except Exception:
            pass
        try:
            self.api.stop()
        except Exception:
            pass


# ============================================================================
#  Gemeinsamer Tabellen-Export fuer die neuen Netzwerk-Layer (xlsx oder CSV)
# ============================================================================
def _export_rows(title, header, rows, basename, status_cb):
    """Exportiert eine Tabelle als .xlsx (wenn openpyxl da ist) sonst als CSV."""
    base = os.path.join(_downloads_dir(), "%s_%s" % (basename, time.strftime("%Y%m%d_%H%M%S")))
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.utils import get_column_letter
        wb = Workbook(); ws = wb.active; ws.title = title[:31]
        HDR = PatternFill("solid", fgColor="1F3B57")
        HF = Font(bold=True, color="FFFFFF", size=11)
        TF = Font(bold=True, size=14, color="1F3B57")
        CENTER = Alignment(horizontal="center", vertical="center")
        thin = Side(style="thin", color="C9D3DC")
        BORD = Border(left=thin, right=thin, top=thin, bottom=thin)
        STRIPE = PatternFill("solid", fgColor="F6F8FA")
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(header))
        ws.cell(row=1, column=1, value=title).font = TF
        ws.cell(row=2, column=1, value="Stand: " + time.strftime("%Y-%m-%d %H:%M:%S"))
        HROW = 4
        for j, lab in enumerate(header, 1):
            c = ws.cell(row=HROW, column=j, value=lab)
            c.fill = HDR; c.font = HF; c.alignment = CENTER; c.border = BORD
        for i, r in enumerate(rows, 1):
            for j, v in enumerate(r, 1):
                c = ws.cell(row=HROW + i, column=j, value=v)
                c.border = BORD
                if i % 2 == 0:
                    c.fill = STRIPE
        for j in range(1, len(header) + 1):
            w = max([len(str(header[j - 1]))] + [len(str(r[j - 1])) for r in rows] or [10])
            ws.column_dimensions[get_column_letter(j)].width = max(8, min(50, w + 2))
        ws.freeze_panes = "A%d" % (HROW + 1)
        p = base + ".xlsx"; wb.save(p)
        status_cb("Excel gespeichert: %s" % p)
        messagebox.showinfo(APP_NAME, "Excel-Tabelle gespeichert:\n\n%s" % p)
        return
    except Exception:
        pass
    import csv
    p = base + ".csv"
    with open(p, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow([title]); w.writerow(["Stand", time.strftime("%Y-%m-%d %H:%M:%S")])
        w.writerow([]); w.writerow(header)
        for r in rows:
            w.writerow(r)
    status_cb("CSV gespeichert: %s" % p)
    messagebox.showinfo(APP_NAME, "openpyxl nicht verfuegbar - CSV exportiert "
                        "(oeffnet direkt in Excel):\n\n%s" % p)


# ============================================================================
# ============================================================================
#  MODUL 9  -  FRITZ!BOX 3272  (TR-064 ueber fritzconnection)
# ============================================================================
# ============================================================================
try:
    from fritzconnection import FritzConnection as _FritzConnection
    HAVE_FRITZ = True
    _FRITZ_ERR = None
except Exception as _fz_exc:   # noqa
    _FritzConnection = None
    HAVE_FRITZ = False
    _FRITZ_ERR = _fz_exc


def fb_config_path():
    return os.path.join(_base_dir(), "fritzbox_config.json")


def fb_load_config():
    try:
        with open(fb_config_path(), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def fb_save_config(cfg):
    try:
        with open(fb_config_path(), "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


class FritzboxModule(ttk.Frame):
    """Layer: AVM Fritz!Box 3272 (TR-064). Geraeteliste + WLAN/Reconnect/Neustart."""

    WLAN_SVC = [("WLANConfiguration1", "2,4 GHz"),
                ("WLANConfiguration2", "5 GHz"),
                ("WLANConfiguration3", "Gast")]

    def __init__(self, parent):
        super().__init__(parent)
        self.cfg = fb_load_config()
        self.ui_q = queue.Queue()
        self.fc = None
        self.rows = []
        self.wlan_vars = {}
        self._poll_running = False
        self._auto_after = None
        self._sync_lock = False
        self._build()
        self._pump()
        self._schedule_auto()

    # ---- UI-Queue ----
    def _pump(self):
        # Robust: ein fehlerhafter Callback darf die UI-Queue nicht beenden
        # (sonst friert der Layer still ein).
        while True:
            try:
                fn = self.ui_q.get_nowait()
            except queue.Empty:
                break
            try:
                fn()
            except Exception as exc:
                print("[UI] Callback-Fehler in %s: %s" % (type(self).__name__, exc))
        self.after(60, self._pump)

    def ui(self, fn):
        self.ui_q.put(fn)

    def submit(self, fn):
        threading.Thread(target=fn, daemon=True).start()

    # ---- Aufbau ----
    def _build(self):
        top = ttk.LabelFrame(self, text="Verbindung")
        top.pack(fill="x", padx=8, pady=6)
        ttk.Label(top, text="IP-Adresse").grid(row=0, column=0, sticky="e", padx=4, pady=3)
        self.ip_var = tk.StringVar(value=self.cfg.get("ip", "192.168.1.1"))
        e_ip = ttk.Entry(top, textvariable=self.ip_var, width=16)
        e_ip.grid(row=0, column=1, padx=4, pady=3, sticky="w")
        ttk.Label(top, text="Benutzer (optional)").grid(row=0, column=2, sticky="e", padx=4)
        self.user_var = tk.StringVar(value=self.cfg.get("user", ""))
        e_user = ttk.Entry(top, textvariable=self.user_var, width=16)
        e_user.grid(row=0, column=3, padx=4, pady=3, sticky="w")
        ttk.Label(top, text="Passwort").grid(row=1, column=0, sticky="e", padx=4)
        self.pw_var = tk.StringVar(value=self.cfg.get("password", ""))
        e_pw = ttk.Entry(top, textvariable=self.pw_var, width=16, show="*")
        e_pw.grid(row=1, column=1, padx=4, pady=3, sticky="w")
        self._aw = watch_addr(self, [e_ip], self.addr_reload, [e_user, e_pw], name="Fritz!Box")
        ttk.Label(top, text="Poll-Intervall (s)").grid(row=1, column=2, sticky="e", padx=4)
        self.poll_var = tk.StringVar(value=str(self.cfg.get("poll_interval", 30)))
        ttk.Entry(top, textvariable=self.poll_var, width=8).grid(row=1, column=3, padx=4, pady=3, sticky="w")

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=8, pady=(0, 4))
        ttk.Button(bar, text="Verbinden / Aktualisieren", style="Accent.TButton",
                   command=self.do_poll).pack(side="left", padx=4)
        ttk.Button(bar, text="Reconnect (neue IP)", command=self.on_reconnect).pack(side="left", padx=4)
        ttk.Button(bar, text="Neustart", style="Danger.TButton", command=self.on_reboot).pack(side="left", padx=4)
        ttk.Button(bar, text="Excel-Export", command=self.export_excel).pack(side="left", padx=4)
        ttk.Button(bar, text="Portfreigaben", command=self.open_portmap).pack(side="left", padx=4)
        self.status_var = tk.StringVar(value="Bereit" if HAVE_FRITZ else
                                       "fritzconnection fehlt  ->  pip install fritzconnection")
        ttk.Label(bar, textvariable=self.status_var, style="Acc.TLabel").pack(side="left", padx=10)

        mid = ttk.Frame(self)
        mid.pack(fill="x", padx=8, pady=(0, 4))
        wl = ttk.LabelFrame(mid, text="WLAN")
        wl.pack(side="left", fill="y", padx=(0, 6))
        for i, (svc, lab) in enumerate(self.WLAN_SVC):
            bv = tk.BooleanVar(value=False)
            cb = ttk.Checkbutton(wl, text=lab, variable=bv,
                                 command=lambda s=svc: self.on_wlan_toggle(s))
            cb.grid(row=i, column=0, padx=10, pady=2, sticky="w")
            cb.config(state="disabled")
            self.wlan_vars[svc] = (bv, cb)
        wan = ttk.LabelFrame(mid, text="WAN / Internet")
        wan.pack(side="left", fill="both", expand=True)
        self.wan = {}
        labels = [("conn", "Verbindung"), ("ext", "Externe IP"), ("up", "Uptime"),
                  ("down", "Downstream"), ("upl", "Upstream")]
        for i, (k, lab) in enumerate(labels):
            ttk.Label(wan, text=lab + ":").grid(row=i // 2, column=(i % 2) * 2, sticky="e", padx=4, pady=2)
            v = tk.StringVar(value="-")
            self.wan[k] = v
            ttk.Label(wan, textvariable=v, style="Dim.TLabel", width=18,
                      anchor="w").grid(row=i // 2, column=(i % 2) * 2 + 1, sticky="w", padx=4)

        summ = ttk.Frame(self)
        summ.pack(fill="x", padx=8, pady=(0, 4))
        self.sum_total = tk.StringVar(value="-")
        self.sum_active = tk.StringVar(value="-")
        for lab, var in (("Geraete gesamt:", self.sum_total), ("aktiv:", self.sum_active)):
            ttk.Label(summ, text=lab).pack(side="left", padx=(8, 2))
            ttk.Label(summ, textvariable=var, width=6, style="Acc.TLabel").pack(side="left")

        outer = ttk.LabelFrame(self, text="Verbundene Geraete")
        outer.pack(fill="both", expand=True, padx=8, pady=6)
        cols = [("#", 4), ("Aktiv", 7), ("Name", 28), ("IP-Adresse", 16),
                ("MAC-Adresse", 18), ("Interface", 12), ("Speed", 12)]
        self._cols = [c[0] for c in cols]
        self.tv = ttk.Treeview(outer, columns=self._cols, show="headings", height=12)
        for lab, w in cols:
            self.tv.heading(lab, text=lab)
            self.tv.column(lab, width=w * 8, anchor="w",
                           stretch=(lab in ("Name", "MAC-Adresse")))
        vs = ttk.Scrollbar(outer, orient="vertical", command=self.tv.yview)
        self.tv.configure(yscrollcommand=vs.set)
        vs.pack(side="right", fill="y")
        self.tv.pack(side="left", fill="both", expand=True)

    # ---- Verbindung ----
    def _conn_kw(self):
        """Zugangsdaten im MAIN-Thread einfrieren (Tk-Variablen sind nicht
        thread-sicher). Wird von allen Aktionen vor dem Worker-Start gerufen."""
        ip = self.ip_var.get().strip()
        user = self.user_var.get().strip()
        pw = self.pw_var.get()
        kw = dict(address=ip, timeout=6)
        if user:
            kw["user"] = user
        if pw:
            kw["password"] = pw
        # Zugangsdaten geaendert -> gecachte Verbindung verwerfen, sonst wuerden
        # WLAN/Reconnect/Neustart weiter an die ALTE Box gehen.
        if getattr(self, "_frozen_kw", None) != kw:
            self.fc = None
        self._frozen_kw = kw
        return kw

    def _connect(self, kw=None):
        if kw is None:
            kw = getattr(self, "_frozen_kw", None) or self._conn_kw()
        self.fc = _FritzConnection(**kw)
        return self.fc

    def _wan_call(self, fc, action, **kw):
        """Erst PPP (DSL, wie 3272), dann IP-Connection versuchen."""
        for svc in ("WANPPPConnection1", "WANIPConnection1"):
            try:
                return fc.call_action(svc, action, **kw)
            except Exception:
                continue
        return {}

    def _wan_call_strict(self, fc, action, **kw):
        """Wie _wan_call, wirft aber den letzten Fehler (fuer SET-Aktionen)."""
        last = None
        for svc in ("WANPPPConnection1", "WANIPConnection1"):
            try:
                return fc.call_action(svc, action, **kw)
            except Exception as e:
                last = e
        raise RuntimeError(_short(last) if last else "keine WAN-Connection gefunden")

    # ---- Portfreigaben (TR-064 PortMapping) ----
    def open_portmap(self):
        if not HAVE_FRITZ:
            messagebox.showwarning(APP_NAME, "fritzconnection ist nicht installiert.")
            return
        if not self.ip_var.get().strip():
            messagebox.showwarning(APP_NAME, "Bitte IP-Adresse eingeben.")
            return
        win = tk.Toplevel(self)
        win.title("Fritz!Box - Portfreigaben")
        win.geometry("820x460")
        cols = ("Aktiv", "Protokoll", "Ext. Port", "Int. Port", "Ziel-IP", "Beschreibung")
        tv = ttk.Treeview(win, columns=cols, show="headings", height=10)
        for c, w in zip(cols, (60, 80, 80, 80, 140, 280)):
            tv.heading(c, text=c)
            tv.column(c, width=w, anchor="w")
        tv.pack(fill="both", expand=True, padx=6, pady=6)

        form = ttk.LabelFrame(win, text="Neue Freigabe")
        form.pack(fill="x", padx=6, pady=(0, 6))
        v_proto = tk.StringVar(value="TCP")
        v_ext = tk.StringVar()
        v_int = tk.StringVar()
        v_cli = tk.StringVar()
        v_desc = tk.StringVar(value="StudioControlApp")
        v_en = tk.BooleanVar(value=True)
        ttk.Label(form, text="Protokoll").grid(row=0, column=0, padx=4, pady=3, sticky="e")
        ttk.Combobox(form, textvariable=v_proto, values=["TCP", "UDP"], width=6,
                     state="readonly").grid(row=0, column=1, padx=4, sticky="w")
        ttk.Label(form, text="Ext. Port").grid(row=0, column=2, padx=4, sticky="e")
        ttk.Entry(form, textvariable=v_ext, width=7).grid(row=0, column=3, padx=4, sticky="w")
        ttk.Label(form, text="Int. Port").grid(row=0, column=4, padx=4, sticky="e")
        ttk.Entry(form, textvariable=v_int, width=7).grid(row=0, column=5, padx=4, sticky="w")
        ttk.Label(form, text="Ziel-IP").grid(row=0, column=6, padx=4, sticky="e")
        ttk.Entry(form, textvariable=v_cli, width=15).grid(row=0, column=7, padx=4, sticky="w")
        ttk.Label(form, text="Beschreibung").grid(row=1, column=0, padx=4, pady=3, sticky="e")
        ttk.Entry(form, textvariable=v_desc, width=30).grid(row=1, column=1, columnspan=4,
                                                            padx=4, sticky="w")
        ttk.Checkbutton(form, text="aktiv", variable=v_en).grid(row=1, column=5, sticky="w")
        st = tk.StringVar(value="")
        ttk.Label(win, textvariable=st, style="Acc.TLabel").pack(anchor="w", padx=6)
        ttk.Label(win, style="Dim.TLabel",
                  text="Hinweis: Freigaben fuer ANDERE Geraete per TR-064 erfordern in der "
                       "Fritz!Box die Berechtigung 'Aenderungen der Sicherheitseinstellungen "
                       "ueber UPnP gestatten' bzw. einen Benutzer mit Rechten 'FRITZ!Box "
                       "Einstellungen'.", wraplength=780, justify="left").pack(
            anchor="w", padx=6, pady=(0, 6))
        entries = []

        def reload():
            st.set("Lese Freigaben ...")
            self._conn_kw()

            def work():
                out, err = [], None
                try:
                    fc = self._connect()
                    n = int(self._wan_call(fc, "GetPortMappingNumberOfEntries")
                            .get("NewPortMappingNumberOfEntries", 0) or 0)
                    for i in range(n):
                        try:
                            e = self._wan_call_strict(fc, "GetGenericPortMappingEntry",
                                                      NewPortMappingIndex=i)
                            out.append(e)
                        except Exception:
                            break
                except Exception as e:
                    err = e

                def apply():
                    try:
                        tv.delete(*tv.get_children())
                        entries[:] = out
                        for e in out:
                            tv.insert("", "end", values=(
                                "ja" if str(e.get("NewEnabled")) in ("1", "True") else "nein",
                                e.get("NewProtocol", ""), e.get("NewExternalPort", ""),
                                e.get("NewInternalPort", ""), e.get("NewInternalClient", ""),
                                e.get("NewPortMappingDescription", "")))
                        st.set("Fehler: %s" % _short(err) if err
                               else "%d Freigabe(n)." % len(out))
                    except tk.TclError:
                        pass
                self.ui(apply)
            self.submit(work)

        def add():
            try:
                ext = int(v_ext.get()); inp = int(v_int.get() or v_ext.get())
                if not (1 <= ext <= 65535 and 1 <= inp <= 65535):
                    raise ValueError
            except Exception:
                messagebox.showwarning(APP_NAME, "Ports 1..65535 eingeben.", parent=win)
                return
            cli = v_cli.get().strip()
            if not TapoModule.looks_like_ip(cli):
                messagebox.showwarning(APP_NAME, "Gueltige Ziel-IP eingeben.", parent=win)
                return
            args = dict(NewRemoteHost="", NewExternalPort=ext, NewProtocol=v_proto.get(),
                        NewInternalPort=inp, NewInternalClient=cli,
                        NewEnabled=1 if v_en.get() else 0,
                        NewPortMappingDescription=v_desc.get().strip() or "StudioControlApp",
                        NewLeaseDuration=0)
            st.set("Lege Freigabe an ...")
            self._conn_kw()

            def work():
                try:
                    self._wan_call_strict(self._connect(), "AddPortMapping", **args)
                    self.ui(reload)
                except Exception as e:
                    self.ui(lambda e=e: st.set("Anlegen fehlgeschlagen: %s" % _short(e)))
            self.submit(work)

        def delete():
            sel = tv.selection()
            if not sel:
                return
            idx = tv.index(sel[0])
            if idx >= len(entries):
                return
            e = entries[idx]
            self._conn_kw()
            if not messagebox.askyesno(APP_NAME, "Freigabe %s %s wirklich loeschen?" % (
                    e.get("NewProtocol"), e.get("NewExternalPort")), parent=win):
                return

            def work():
                try:
                    self._wan_call_strict(self._connect(), "DeletePortMapping",
                                          NewRemoteHost=e.get("NewRemoteHost", "") or "",
                                          NewExternalPort=int(e.get("NewExternalPort")),
                                          NewProtocol=e.get("NewProtocol"))
                    self.ui(reload)
                except Exception as ex:
                    self.ui(lambda ex=ex: st.set("Loeschen fehlgeschlagen: %s" % _short(ex)))
            self.submit(work)

        bb = ttk.Frame(form)
        bb.grid(row=1, column=6, columnspan=2, sticky="e", padx=4)
        ttk.Button(bb, text="Anlegen", style="Accent.TButton", command=add).pack(side="left", padx=2)
        ttk.Button(bb, text="Markierte loeschen", style="Danger.TButton",
                   command=delete).pack(side="left", padx=2)
        ttk.Button(bb, text="Neu laden", command=reload).pack(side="left", padx=2)
        reload()

    # ---- Poll ----
    # v1.11.0: neue Adresse sofort uebernehmen und neu abfragen
    def addr_reload(self):
        ip = addr_clean(self.ip_var.get())
        if ip != self.ip_var.get().strip():
            self.ip_var.set(ip)
        self.save_state()
        self.fc = None                     # alte Verbindung verwerfen
        studio_recheck(self, 1200)
        if not ip:
            return
        if not HAVE_FRITZ:
            studio_toast("Fritz!Box: Adresse gespeichert (Bibliothek fehlt)", "warn")
            return
        if not (True):
            studio_toast("Fritz!Box: Adresse gespeichert - Zugangsdaten fehlen", "warn")
            return
        studio_toast("Fritz!Box: lade %s ..." % ip)
        when_idle(self, self.do_poll)

    def status_targets(self):
        ip = addr_clean(self.ip_var.get())
        return [(ip, 49000)] if ip else []

    def do_poll(self):
        if self._poll_running:
            return
        if not HAVE_FRITZ:
            messagebox.showwarning(APP_NAME, "fritzconnection ist nicht installiert.\n\n"
                                   "pip install fritzconnection\n\noder die EXE mit "
                                   "build_exe.bat neu bauen.")
            return
        self._poll_running = True
        self._conn_kw()
        self.status_var.set("Verbinde mit %s ..." % self.ip_var.get().strip())

        def work():
            devices = []; wan = {}; wlan = {}; err = None; model = ""
            try:
                fc = self._connect()
                model = getattr(fc, "modelname", "") or ""
                devices = self._get_hosts(fc)
                wan = self._get_wan(fc)
                wlan = self._get_wlan(fc)
            except Exception as e:
                err = _short(e)

            def apply():
                self._poll_running = False
                if err:
                    self.status_var.set("Fehler: %s" % err)
                    return
                self._fill_table(devices)
                for k, v in wan.items():
                    if k in self.wan:
                        self.wan[k].set(v)
                self._sync_lock = True
                for svc, (bv, cb) in self.wlan_vars.items():
                    st = wlan.get(svc)
                    if st is None:
                        cb.config(state="disabled")
                    else:
                        cb.config(state="normal")
                        bv.set(bool(st))
                self._sync_lock = False
                tot = len(devices)
                act = sum(1 for d in devices if d.get("active"))
                self.sum_total.set(str(tot))
                self.sum_active.set(str(act))
                self.status_var.set("OK%s %s  %s" % (
                    (" [" + model + "]") if model else "",
                    self.ip_var.get().strip(), time.strftime("%H:%M:%S")))
            self.ui(apply)
        self.submit(work)

    def _get_hosts(self, fc):
        out = []
        try:
            n = int(fc.call_action("Hosts1", "GetHostNumberOfEntries")
                    ["NewHostNumberOfEntries"])
        except Exception:
            n = 0
        for i in range(n):
            try:
                h = fc.call_action("Hosts1", "GetGenericHostEntry", NewIndex=i)
            except Exception:
                continue
            ip = h.get("NewIPAddress", "")
            d = dict(name=h.get("NewHostName", ""), ip=ip,
                     mac=h.get("NewMACAddress", ""),
                     active=bool(h.get("NewActive")),
                     iface=h.get("NewInterfaceType", ""), speed="")
            if ip and d["active"]:
                try:
                    x = fc.call_action("Hosts1", "X_AVM-DE_GetSpecificHostEntryByIP",
                                       NewIPAddress=ip)
                    d["iface"] = x.get("NewX_AVM-DE_InterfaceType", d["iface"]) or d["iface"]
                    spd = str(x.get("NewX_AVM-DE_Speed", "") or "")
                    if spd and spd != "0":
                        d["speed"] = spd + " Mbit/s"
                except Exception:
                    pass
            out.append(d)
        out.sort(key=lambda r: (not r["active"], (r["name"] or "").lower()))
        return out

    def _get_wan(self, fc):
        w = {}
        try:
            s = self._wan_call(fc, "GetStatusInfo")
            w["conn"] = s.get("NewConnectionStatus", "")
            w["up"] = self._fmt_uptime(int(s.get("NewUptime", 0) or 0))
        except Exception:
            pass
        try:
            e = self._wan_call(fc, "GetExternalIPAddress")
            w["ext"] = e.get("NewExternalIPAddress", "")
        except Exception:
            pass
        try:
            c = fc.call_action("WANCommonInterfaceConfig1", "GetCommonLinkProperties")
            dn = int(c.get("NewLayer1DownstreamMaxBitRate", 0) or 0)
            upr = int(c.get("NewLayer1UpstreamMaxBitRate", 0) or 0)
            w["down"] = "%.1f Mbit/s" % (dn / 1e6)
            w["upl"] = "%.1f Mbit/s" % (upr / 1e6)
        except Exception:
            pass
        return w

    def _get_wlan(self, fc):
        out = {}
        for svc, _lab in self.WLAN_SVC:
            try:
                r = fc.call_action(svc, "GetInfo")
                out[svc] = bool(r.get("NewEnable"))
            except Exception:
                out[svc] = None
        return out

    @staticmethod
    def _fmt_uptime(sec):
        d, rem = divmod(int(sec), 86400)
        h, rem = divmod(rem, 3600)
        m, _s = divmod(rem, 60)
        if d:
            return "%dd %02dh %02dm" % (d, h, m)
        return "%02dh %02dm" % (h, m)

    def _fill_table(self, devices):
        self.rows = devices
        self.tv.delete(*self.tv.get_children())
        for i, d in enumerate(devices, 1):
            self.tv.insert("", "end", values=(
                i, "JA" if d["active"] else "-", d["name"], d["ip"],
                d["mac"], d["iface"], d["speed"]))

    # ---- Aktionen ----
    def on_wlan_toggle(self, svc):
        self._conn_kw()
        if self._sync_lock or not HAVE_FRITZ:
            return
        want = self.wlan_vars[svc][0].get()

        def work():
            try:
                fc = self.fc or self._connect()
                fc.call_action(svc, "SetEnable", NewEnable=1 if want else 0)
                self.ui(lambda: self.status_var.set(
                    "WLAN %s -> %s" % (svc, "AN" if want else "AUS")))
                self.ui(lambda: self.after(1200, self.do_poll))
            except Exception as e:
                self.ui(lambda e=e: self.status_var.set("WLAN-Fehler: %s" % _short(e)))
        self.submit(work)

    def on_reconnect(self):
        self._conn_kw()
        if not HAVE_FRITZ:
            messagebox.showwarning(APP_NAME, "fritzconnection ist nicht installiert.")
            return
        if not messagebox.askyesno(APP_NAME, "Internetverbindung trennen und neu "
                                   "aufbauen?\nDie Fritz!Box erhaelt dabei in der "
                                   "Regel eine neue oeffentliche IP-Adresse."):
            return
        self.status_var.set("Reconnect ...")

        def work():
            try:
                fc = self.fc or self._connect()
                self._wan_call_strict(fc, "ForceTermination")   # v1.9.3: Fehler melden
                self.ui(lambda: self.status_var.set("Reconnect ausgeloest - warte ..."))
                self.ui(lambda: self.after(8000, self.do_poll))
            except Exception as e:
                self.ui(lambda e=e: self.status_var.set("Reconnect-Fehler: %s" % _short(e)))
        self.submit(work)

    def on_reboot(self):
        self._conn_kw()
        if not HAVE_FRITZ:
            messagebox.showwarning(APP_NAME, "fritzconnection ist nicht installiert.")
            return
        if not messagebox.askyesno(APP_NAME, "Fritz!Box wirklich NEU STARTEN?\n\n"
                                   "Alle Verbindungen brechen ab, die Box ist "
                                   "ca. 2 Minuten offline."):
            return
        self.status_var.set("Neustart ...")

        def work():
            try:
                fc = self.fc or self._connect()
                fc.call_action("DeviceConfig1", "Reboot")
                self.ui(lambda: self.status_var.set(
                    "Neustart ausgeloest - Box ist ca. 2 Min offline"))
            except Exception as e:
                self.ui(lambda e=e: self.status_var.set("Neustart-Fehler: %s" % _short(e)))
        self.submit(work)

    def export_excel(self):
        header = ["#", "Aktiv", "Name", "IP-Adresse", "MAC-Adresse", "Interface", "Speed"]
        rows = [[i, "JA" if d["active"] else "NEIN", d["name"], d["ip"],
                 d["mac"], d["iface"], d["speed"]]
                for i, d in enumerate(self.rows, 1)]
        _export_rows("Fritz!Box - Verbundene Geraete", header, rows,
                     "Fritzbox_Geraete", lambda s: self.status_var.set(s))

    # ---- Auto-Poll / Persistenz ----
    def _schedule_auto(self):
        if self._auto_after is not None:
            try:
                self.after_cancel(self._auto_after)
            except Exception:
                pass
            self._auto_after = None
        try:
            iv = int(self.poll_var.get())
        except Exception:
            iv = 0
        if iv > 0:
            self._auto_after = self.after(iv * 1000, self._auto_tick)

    def _auto_tick(self):
        if HAVE_FRITZ and self.ip_var.get().strip():
            self.do_poll()
        self._schedule_auto()

    def save_state(self):
        try:
            _old_iv = (getattr(self, "cfg", None) or {}).get("poll_interval")
            # v1.8.0: vorhandene Keys erhalten (update statt Neuaufbau)
            if not isinstance(getattr(self, "cfg", None), dict):
                self.cfg = {}
            self.cfg.update({
                "ip": self.ip_var.get().strip(),
                "user": self.user_var.get().strip(),
                "password": self.pw_var.get(),
                "poll_interval": int(self.poll_var.get()) if self.poll_var.get().isdigit() else 30,
            })
            fb_save_config(self.cfg)
            # v1.9.3: Countdown nur bei geaendertem Intervall neu starten (sonst
            # verhindert haeufiges Reiter-Wechseln den Auto-Poll)
            if self.cfg.get("poll_interval") != _old_iv:
                self._schedule_auto()
        except Exception:
            pass


# ============================================================================
# ============================================================================
#  MODUL 10  -  SPEEDPORT SMART 4 Typ B  (JSON-API ueber speedport-api)
# ============================================================================
# ============================================================================
try:
    from speedport import Speedport as _Speedport
    HAVE_SPEEDPORT = True
    _SP_ERR = None
except Exception as _sp_exc:   # noqa
    _Speedport = None
    HAVE_SPEEDPORT = False
    _SP_ERR = _sp_exc


def sp2_config_path():
    return os.path.join(_base_dir(), "speedport_config.json")


def sp2_load_config():
    try:
        with open(sp2_config_path(), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def sp2_save_config(cfg):
    try:
        with open(sp2_config_path(), "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


def _sp_get(obj, *names, default=""):
    """Wert aus dict ODER Objekt-Attribut holen (mehrere moegliche Namen).
    Bei dicts wird auch der Speedport-Rohschluessel 'mdevice_<name>' geprueft."""
    for n in names:
        if isinstance(obj, dict):
            for k in (n, "mdevice_" + n):
                v = obj.get(k)
                if v not in (None, ""):
                    return v
        else:
            try:
                v = getattr(obj, n)
            except Exception:
                v = None
            if v not in (None, ""):
                return v
    return default


class SpeedportModule(ttk.Frame):
    """Layer: Telekom Speedport Smart 4 Typ B (192.168.0.1) ueber die JSON-API."""

    def __init__(self, parent):
        super().__init__(parent)
        self.cfg = sp2_load_config()
        self.ui_q = queue.Queue()
        self.rows = []
        self._poll_running = False
        self._busy = False
        self._auto_after = None
        self._conn_ip = ""
        self._conn_pw = ""
        self.hist = self._hist_load()
        self._build()
        for e in self.hist[-300:]:
            self._hist_show(e)
        self._pump()
        self._schedule_auto()

    # ---- UI-Queue ----
    def _pump(self):
        # Robust: ein fehlerhafter Callback darf die UI-Queue nicht beenden
        # (sonst friert der Layer still ein).
        while True:
            try:
                fn = self.ui_q.get_nowait()
            except queue.Empty:
                break
            try:
                fn()
            except Exception as exc:
                print("[UI] Callback-Fehler in %s: %s" % (type(self).__name__, exc))
        self.after(60, self._pump)

    def ui(self, fn):
        self.ui_q.put(fn)

    def submit(self, fn):
        threading.Thread(target=fn, daemon=True).start()

    # ---- Aufbau ----
    def _build(self):
        top = ttk.LabelFrame(self, text="Verbindung")
        top.pack(fill="x", padx=8, pady=6)
        ttk.Label(top, text="IP-Adresse").grid(row=0, column=0, sticky="e", padx=4, pady=3)
        self.ip_var = tk.StringVar(value=self.cfg.get("ip", "192.168.0.1"))
        e_ip = ttk.Entry(top, textvariable=self.ip_var, width=16)
        e_ip.grid(row=0, column=1, padx=4, pady=3, sticky="w")
        ttk.Label(top, text="Geraetepasswort").grid(row=0, column=2, sticky="e", padx=4)
        self.pw_var = tk.StringVar(value=self.cfg.get("password", ""))
        e_pw = ttk.Entry(top, textvariable=self.pw_var, width=16, show="*")
        e_pw.grid(row=0, column=3, padx=4, pady=3, sticky="w")
        self._aw = watch_addr(self, [e_ip], self.addr_reload, [e_pw], name="Speedport")
        ttk.Label(top, text="Poll-Intervall (s)").grid(row=1, column=0, sticky="e", padx=4)
        self.poll_var = tk.StringVar(value=str(self.cfg.get("poll_interval", 30)))
        ttk.Entry(top, textvariable=self.poll_var, width=8).grid(row=1, column=1, padx=4, pady=3, sticky="w")

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=8, pady=(0, 4))
        ttk.Button(bar, text="Verbinden / Aktualisieren", style="Accent.TButton",
                   command=self.do_poll).pack(side="left", padx=4)
        ttk.Button(bar, text="WLAN an", command=lambda: self.on_action("wifi_on")).pack(side="left", padx=2)
        ttk.Button(bar, text="WLAN aus", command=lambda: self.on_action("wifi_off")).pack(side="left", padx=2)
        ttk.Button(bar, text="Gast-WLAN an", command=lambda: self.on_action("guest_on")).pack(side="left", padx=2)
        ttk.Button(bar, text="Gast-WLAN aus", command=lambda: self.on_action("guest_off")).pack(side="left", padx=2)
        ttk.Button(bar, text="Reconnect", command=lambda: self.on_action("reconnect")).pack(side="left", padx=2)
        ttk.Button(bar, text="Neustart", style="Danger.TButton",
                   command=lambda: self.on_action("reboot", confirm=True)).pack(side="left", padx=2)
        ttk.Button(bar, text="Excel-Export", command=self.export_excel).pack(side="left", padx=4)

        bar2 = ttk.Frame(self)
        bar2.pack(fill="x", padx=8, pady=(0, 4))
        self.status_var = tk.StringVar(value="Bereit" if HAVE_SPEEDPORT else
                                       "speedport-api fehlt  ->  pip install speedport-api")
        ttk.Label(bar2, textvariable=self.status_var, style="Acc.TLabel").pack(side="left", padx=6)

        info = ttk.LabelFrame(self, text="Status / Internet")
        info.pack(fill="x", padx=8, pady=(0, 4))
        self.info = {}
        labels = [("model", "Modell/Firmware"), ("online", "Internet"),
                  ("ext", "Externe IP"), ("up", "Uptime"),
                  ("down", "Downstream"), ("upl", "Upstream")]
        for i, (k, lab) in enumerate(labels):
            ttk.Label(info, text=lab + ":").grid(row=i // 2, column=(i % 2) * 2, sticky="e", padx=4, pady=2)
            v = tk.StringVar(value="-")
            self.info[k] = v
            ttk.Label(info, textvariable=v, style="Dim.TLabel", width=26,
                      anchor="w").grid(row=i // 2, column=(i % 2) * 2 + 1, sticky="w", padx=4)

        summ = ttk.Frame(self)
        summ.pack(fill="x", padx=8, pady=(0, 4))
        self.sum_total = tk.StringVar(value="-")
        self.sum_active = tk.StringVar(value="-")
        for lab, var in (("Geraete gesamt:", self.sum_total), ("verbunden:", self.sum_active)):
            ttk.Label(summ, text=lab).pack(side="left", padx=(8, 2))
            ttk.Label(summ, textvariable=var, width=6, style="Acc.TLabel").pack(side="left")

        outer = ttk.LabelFrame(self, text="Verbundene Geraete")
        outer.pack(fill="both", expand=True, padx=8, pady=6)
        cols = [("#", 4), ("Verbunden", 9), ("Name", 28), ("IP-Adresse", 16),
                ("MAC-Adresse", 18), ("Typ", 12)]
        self._cols = [c[0] for c in cols]
        self.tv = ttk.Treeview(outer, columns=self._cols, show="headings", height=10)
        for lab, w in cols:
            self.tv.heading(lab, text=lab)
            self.tv.column(lab, width=w * 8, anchor="w",
                           stretch=(lab in ("Name", "MAC-Adresse")))
        vs = ttk.Scrollbar(outer, orient="vertical", command=self.tv.yview)
        self.tv.configure(yscrollcommand=vs.set)
        vs.pack(side="right", fill="y")
        self.tv.pack(side="left", fill="both", expand=True)

        hf = ttk.LabelFrame(self, text="Verbindungs-Historie (Ereignisse + 15-min-Stuetzpunkte)")
        hf.pack(fill="x", padx=8, pady=(0, 4))
        hbar = ttk.Frame(hf)
        hbar.pack(fill="x", padx=4, pady=(2, 2))
        ttk.Button(hbar, text="Historie exportieren", command=self.export_history).pack(side="left", padx=2)
        ttk.Button(hbar, text="Historie leeren", command=self.clear_history).pack(side="left", padx=2)
        hcols = [("Zeit", 18), ("Internet", 10), ("Down", 12), ("Up", 12),
                 ("Externe IP", 16), ("Ereignis", 40)]
        self.hist_tv = ttk.Treeview(hf, columns=[c[0] for c in hcols], show="headings", height=5)
        for lab, w in hcols:
            self.hist_tv.heading(lab, text=lab)
            self.hist_tv.column(lab, width=w * 8, anchor="w", stretch=(lab == "Ereignis"))
        hs = ttk.Scrollbar(hf, orient="vertical", command=self.hist_tv.yview)
        self.hist_tv.configure(yscrollcommand=hs.set)
        hs.pack(side="right", fill="y")
        self.hist_tv.pack(fill="x", padx=4, pady=(0, 4))

        diag = ttk.LabelFrame(self, text="Diagnose / Log")
        diag.pack(fill="x", padx=8, pady=(0, 6))
        self.log_txt = ScrolledText(diag, height=6, font=("Consolas", 9), wrap="word")
        self.log_txt.configure(bg=THEME["input"], fg=THEME["ink"],
                               insertbackground=THEME["ink"], relief="flat",
                               highlightthickness=0)
        self.log_txt.pack(fill="x", padx=4, pady=4)
        self._log("Bereit." if HAVE_SPEEDPORT else
                  "speedport-api fehlt -> pip install speedport-api")

    def _log(self, msg):
        try:
            ts = time.strftime("%H:%M:%S")
            self.log_txt.insert("end", "[%s] %s\n" % (ts, msg))
            self.log_txt.see("end")
        except Exception:
            pass

    # ---- speedport-api Adapter (async in eigenem Loop) ----
    #  API der Bibliothek 'speedport-api' (getestet gegen 0.6.0):
    #    sp = Speedport(host, password, https=False)
    #    await sp.create()          -> initialisiert + erster update_status()
    #    await sp.login(password)   -> Anmeldung (fuer Geraeteliste/Aktionen)
    #    await sp.update_status()   -> Status-Dict
    #    await sp.update_ip_data()  -> IP-Daten (externe IP)
    #    devmap = await sp.devices  -> PROPERTY (Coroutine!) -> {mac: WlanDevice}
    #    Aktionen: wifi_on/wifi_off/wifi_guest_on/wifi_guest_off/reconnect/reboot
    def _new_sp(self):
        # WICHTIG: laeuft im Worker-Thread -> KEINE Tk-Variablen hier lesen,
        # sondern die im Main-Thread eingefrorenen Werte verwenden.
        ip = self._conn_ip
        pw = self._conn_pw
        for kw in (dict(host=ip, password=pw, https=False),
                   dict(host=ip, password=pw),
                   dict(host=ip)):
            try:
                return _Speedport(**kw)
            except TypeError:
                continue
        return _Speedport(ip)

    def _alog(self, msg):
        """Log aus dem Worker-Thread heraus (thread-sicher ueber UI-Queue)."""
        self.ui(lambda m=msg: self._log(m))

    async def _await(self, coro, timeout, label):
        """Coroutine mit hartem Zeitlimit ausfuehren + loggen. Nichts darf den
        ganzen Poll blockieren (login() haengt auf manchen Speedports)."""
        try:
            r = await asyncio.wait_for(coro, timeout=timeout)
            self._alog("%s: ok" % label)
            return True, r
        except asyncio.TimeoutError:
            self._alog("%s: TIMEOUT nach %ss (uebersprungen)" % (label, timeout))
        except Exception as e:
            self._alog("%s: %s" % (label, _short(e)))
        return False, None

    async def _open(self, sp):
        """Nur die API-Session aufbauen. create() ruft intern update_status()
        auf (unauth) - self._api wird dabei gesetzt, evtl. Fehler wird geschluckt.
        KEIN login hier - Status + Geraeteliste brauchen keine Anmeldung."""
        cr = getattr(sp, "create", None)
        if cr:
            await self._await(cr(), 12, "create()")

    async def _try_login(self, sp):
        try:
            ok, _r = await self._await(sp.login(self._conn_pw), 8, "login()")
            return ok
        except TypeError:
            ok, _r = await self._await(sp.login(), 8, "login()")
            return ok

    async def _close(self, sp):
        for c in ("close", "logout"):
            try:
                f = getattr(sp, c, None)
                if f:
                    r = f()
                    if asyncio.iscoroutine(r):
                        await r
            except Exception:
                pass

    def _run(self, coro_factory, timeout=25):
        loop = asyncio.new_event_loop()
        try:
            return loop.run_until_complete(
                asyncio.wait_for(coro_factory(loop), timeout=timeout))
        finally:
            # v1.9.3: offene Tasks sauber abbrechen (sonst "Task was destroyed")
            try:
                pending = [t for t in asyncio.all_tasks(loop) if not t.done()]
                for t in pending:
                    t.cancel()
                if pending:
                    loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
                loop.run_until_complete(loop.shutdown_asyncgens())
            except Exception:
                pass
            loop.close()

    async def _devices_prop(self, sp):
        d = sp.devices
        if asyncio.iscoroutine(d):
            d = await d
        if isinstance(d, dict):
            return list(d.values())
        return list(d) if d else []

    async def _raw_devices(self, sp, auth):
        """DeviceList.json direkt holen (auth=True -> mit Login-Key entschl.)
        und die addm*-Listen selbst zusammenbauen."""
        api = getattr(sp, "_api", None) or getattr(sp, "api", None)
        conn = getattr(api, "_api", None) or getattr(api, "api", None)
        if conn is None:
            return []
        ok, data = await self._await(conn.get("data/DeviceList.json", auth=auth),
                                     10, "DeviceList.json (auth=%s)" % auth)
        if not ok or not isinstance(data, dict):
            return []
        out = []
        for key in ("addmlandevice", "addmwlan5device", "addmwlandevice",
                    "addmdevice"):
            out += data.get(key, []) or []
        return out

    async def _fetch(self, sp):
        # 1) Status (unauth, jede Abfrage einzeln mit Zeitlimit)
        await self._await(sp.update_status(), 8, "update_status()")
        # 2) Geraeteliste OHNE Login versuchen (Property nutzt DEFAULT_KEY)
        ok, res = await self._await(self._devices_prop(sp), 10, "sp.devices")
        devices = res if (ok and res) else []
        if not devices:
            devices = await self._raw_devices(sp, auth=False)
        # 3) Wenn immer noch leer -> einmal anmelden und mit Login-Key holen
        if not devices:
            if await self._try_login(sp):
                ok, res = await self._await(self._devices_prop(sp), 10, "sp.devices (nach Login)")
                devices = res if (ok and res) else []
                if not devices:
                    devices = await self._raw_devices(sp, auth=True)
                # externe IP gibt es nur nach Login
                await self._await(sp.update_ip_data(), 6, "update_ip_data()")
        self._alog("Geraete gesamt: %d" % len(devices))
        # 4) Statuswerte einsammeln (sp.get prueft _status + _ip_data)
        g = getattr(sp, "get", lambda *a, **k: "")
        status = dict(
            device_name=g("device_name", "") or g("hardware_version", ""),
            firmware=g("firmware_version", ""),
            onlinestatus=g("onlinestatus", ""),
            public_ip=g("public_ip_v4", ""),
            uptime=g("inet_uptime", ""),
            dsl_down=g("dsl_downstream", ""),
            dsl_up=g("dsl_upstream", ""),
            inet_down=g("inet_download", ""),
            inet_up=g("inet_upload", ""),
        )
        have = [k for k, v in status.items() if v not in (None, "")]
        self._alog("Status-Felder: %s" % (", ".join(have) or "keine"))
        return devices, status

    # ---- Poll ----
    # v1.11.0: neue Adresse sofort uebernehmen und neu abfragen
    def addr_reload(self):
        ip = addr_clean(self.ip_var.get())
        if ip != self.ip_var.get().strip():
            self.ip_var.set(ip)
        self.save_state()
        studio_recheck(self, 1200)
        if not ip:
            return
        if not HAVE_SPEEDPORT:
            studio_toast("Speedport: Adresse gespeichert (Bibliothek fehlt)", "warn")
            return
        if not (self.pw_var.get()):
            studio_toast("Speedport: Adresse gespeichert - Zugangsdaten fehlen", "warn")
            return
        studio_toast("Speedport: lade %s ..." % ip)
        when_idle(self, self.do_poll)

    def status_targets(self):
        ip = addr_clean(self.ip_var.get())
        return [(ip, 80)] if ip else []

    def do_poll(self):
        if self._poll_running:
            return
        if not HAVE_SPEEDPORT:
            messagebox.showwarning(APP_NAME, "Die Bibliothek 'speedport-api' ist nicht "
                                   "installiert.\n\npip install speedport-api\n\noder die "
                                   "EXE mit build_exe.bat neu bauen.")
            return
        self._poll_running = True
        self._conn_ip = self.ip_var.get().strip()   # Tk-Var im Main-Thread lesen
        self._conn_pw = self.pw_var.get()
        self.status_var.set("Verbinde mit %s ..." % self._conn_ip)
        self._log("--- Verbinde mit %s ---" % self._conn_ip)

        def work():
            devices = []; status = {}; err = None

            async def runner(_loop):
                sp = self._new_sp()
                try:
                    await self._open(sp)
                    return await self._fetch(sp)
                finally:
                    await self._close(sp)
            try:
                devices, status = self._run(runner, timeout=50)
            except Exception as e:
                import traceback
                err = _short(e) or type(e).__name__     # v1.9.3: Timeout hat leeren Text
                tb = traceback.format_exc()
                self._alog("ABBRUCH: %s" % err)
                for ln in tb.strip().splitlines()[-4:]:
                    self._alog(ln)

            def apply():
                self._poll_running = False
                if err:
                    self.status_var.set("Fehler: %s" % err)
                    self._log("Fehler: %s" % err)
                    self._hist_add(None, err)
                    return
                self._fill_table(devices)
                self._fill_status(status)
                self._hist_add(status, None)
                self.status_var.set("OK  %s  %d Geraete  %s" % (
                    self.ip_var.get().strip(), len(devices), time.strftime("%H:%M:%S")))
                self._log("Fertig: %d Geraete, %d verbunden." % (
                    len(devices), sum(1 for d in self.rows if d.get("active"))))
            self.ui(apply)
        self.submit(work)

    def _dev_active(self, d):
        v = _sp_get(d, "connected", "active", "online", "is_connected", default=None)
        if isinstance(v, str):
            return v.strip().lower() in ("1", "true", "online", "connected", "ja", "yes")
        return bool(v)

    @staticmethod
    def _dev_type(d):
        t = _sp_get(d, "type", "connection", "interface", default="")
        m = {"lan": "LAN", "wlan": "WLAN 2,4 GHz", "wlan5": "WLAN 5 GHz",
             "0": "LAN", "1": "WLAN 2,4 GHz", "2": "WLAN 5 GHz"}
        return m.get(str(t).lower(), str(t))

    def _fill_table(self, devices):
        norm = []
        for d in devices:
            norm.append(dict(
                name=str(_sp_get(d, "name", "hostname", "devicename", default="")),
                ip=str(_sp_get(d, "ipv4", "ip", "ipaddress", default="")),
                mac=str(_sp_get(d, "mac", "macaddress", "physaddress", default="")),
                typ=self._dev_type(d),
                active=self._dev_active(d)))
        norm.sort(key=lambda r: (not r["active"], r["name"].lower()))
        self.rows = norm
        self.tv.delete(*self.tv.get_children())
        for i, d in enumerate(norm, 1):
            self.tv.insert("", "end", values=(
                i, "JA" if d["active"] else "-", d["name"], d["ip"], d["mac"], d["typ"]))
        self.sum_total.set(str(len(norm)))
        self.sum_active.set(str(sum(1 for d in norm if d["active"])))

    @staticmethod
    def _fmt_rate(v):
        try:
            n = int(v)
        except Exception:
            return str(v) if v not in (None, "") else "-"
        if n <= 0:
            return "-"
        if n >= 1000:
            return "%.0f Mbit/s" % (n / 1000.0)
        return "%d kbit/s" % n

    def _fill_status(self, status):
        model = str(status.get("device_name", "") or "")
        fw = str(status.get("firmware", "") or "")
        self.info["model"].set((model + "  " + fw).strip() or "-")
        self.info["online"].set(str(status.get("onlinestatus", "") or "-"))
        self.info["ext"].set(str(status.get("public_ip", "") or "-"))
        upt = status.get("uptime", "")
        self.info["up"].set(str(upt).replace("T", " ") if upt else "-")
        self.info["down"].set(self._fmt_rate(status.get("dsl_down") or status.get("inet_down")))
        self.info["upl"].set(self._fmt_rate(status.get("dsl_up") or status.get("inet_up")))

    # ---- Aktionen ----
    def on_action(self, what, confirm=False):
        if not HAVE_SPEEDPORT:
            messagebox.showwarning(APP_NAME, "Die Bibliothek 'speedport-api' ist nicht installiert.")
            return
        if confirm and not messagebox.askyesno(APP_NAME, "Speedport wirklich neu starten?\n\n"
                                                "Alle Verbindungen brechen ab."):
            return
        if self._busy:
            return
        self._busy = True
        self._conn_ip = self.ip_var.get().strip()   # Tk-Var im Main-Thread lesen
        self._conn_pw = self.pw_var.get()
        # Name -> moegliche Methodennamen (defensiv, je nach Lib-Version)
        method_map = {
            "wifi_on": ("wifi_on",),
            "wifi_off": ("wifi_off",),
            "guest_on": ("wifi_guest_on",),
            "guest_off": ("wifi_guest_off",),
            "reconnect": ("reconnect",),
            "reboot": ("reboot", "reboot_device"),
        }
        names = method_map.get(what, (what,))
        self.status_var.set("Aktion: %s ..." % what)
        self._log("--- Aktion: %s ---" % what)

        def work():
            err = None

            async def runner(_loop):
                sp = self._new_sp()
                try:
                    await self._open(sp)
                    if not await self._try_login(sp):
                        raise RuntimeError("Login fehlgeschlagen - Aktion braucht Anmeldung")
                    fn = None
                    for nm in names:
                        fn = getattr(sp, nm, None)
                        if fn:
                            break
                    if fn is None:
                        raise RuntimeError("Funktion '%s' in speedport-api nicht vorhanden" % names[0])
                    r = fn()
                    if asyncio.iscoroutine(r):
                        await asyncio.wait_for(r, timeout=15)
                    self._alog("%s(): ausgefuehrt" % names[0])
                finally:
                    await self._close(sp)
            try:
                self._run(runner, timeout=45)
            except Exception as e:
                err = _short(e) or type(e).__name__

            def done():
                self._busy = False
                if err:
                    self.status_var.set("Fehler: %s" % err)
                else:
                    self.status_var.set("Aktion '%s' ausgefuehrt" % what)
                    if what != "reboot":
                        self.after(1500, self.do_poll)
            self.ui(done)
        self.submit(work)

    def export_excel(self):
        header = ["#", "Verbunden", "Name", "IP-Adresse", "MAC-Adresse", "Typ"]
        rows = [[i, "JA" if d["active"] else "NEIN", d["name"], d["ip"], d["mac"], d["typ"]]
                for i, d in enumerate(self.rows, 1)]
        _export_rows("Speedport - Verbundene Geraete", header, rows,
                     "Speedport_Geraete", lambda s: self.status_var.set(s))

    # ---- Verbindungs-Historie (v1.7.0) ----
    #  Nutzt NUR die bereits bestaetigten Statuswerte (onlinestatus, inet_uptime,
    #  public_ip_v4, dsl_down/up). Ereignisse werden aus Aenderungen abgeleitet:
    #  neue externe IP, neuer Verbindungszeitpunkt (= Reconnect), offline,
    #  Poll-Fehler. Gespeichert in speedport_history.json (max. SP_HIST_MAX).
    SP_HIST_MAX = 5000

    def _hist_path(self):
        return os.path.join(_base_dir(), "speedport_history.json")

    def _hist_load(self):
        try:
            with open(self._hist_path(), "r", encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, list) else []
        except Exception:
            return []

    def _hist_save(self):
        try:
            with open(self._hist_path(), "w", encoding="utf-8") as f:
                json.dump(self.hist[-self.SP_HIST_MAX:], f, indent=1)
        except Exception:
            pass

    def _hist_add(self, status, err):
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        last = self.hist[-1] if self.hist else None
        if err:
            e = dict(t=ts, online="-", down="-", up="-", ext="-", uptime="",
                     ev="Poll-Fehler: %s" % err)
        else:
            e = dict(t=ts,
                     online=str(status.get("onlinestatus", "") or "-"),
                     down=self._fmt_rate(status.get("dsl_down") or status.get("inet_down")),
                     up=self._fmt_rate(status.get("dsl_up") or status.get("inet_up")),
                     ext=str(status.get("public_ip", "") or "-"),
                     uptime=str(status.get("uptime", "") or ""))
            evs = []
            if last is None:
                evs.append("Start Aufzeichnung")
            else:
                if last.get("ext") not in ("-", "", None) and e["ext"] != last.get("ext"):
                    evs.append("Externe IP gewechselt (%s)" % last.get("ext"))
                if last.get("uptime") and e["uptime"] and e["uptime"] != last.get("uptime"):
                    evs.append("Neu verbunden (Reconnect)")
                if e["online"] != last.get("online"):
                    evs.append("Status: %s -> %s" % (last.get("online"), e["online"]))
                if (last.get("down"), last.get("up")) != (e["down"], e["up"]) \
                        and last.get("down") not in ("-", None):
                    evs.append("Sync-Rate geaendert")
            e["ev"] = ", ".join(evs)
        # Nur Ereignisse + alle 15 min einen Stuetzpunkt speichern (keine Datenflut)
        keep = bool(e["ev"]) or last is None
        if not keep and last is not None:
            try:
                t_last = time.mktime(time.strptime(last["t"], "%Y-%m-%d %H:%M:%S"))
                keep = (time.time() - t_last) >= 900
            except Exception:
                keep = True
        if keep:
            self.hist.append(e)
            if len(self.hist) > self.SP_HIST_MAX:
                self.hist = self.hist[-self.SP_HIST_MAX:]
            self._hist_save()
            self._hist_show(e)

    def _hist_show(self, e):
        try:
            self.hist_tv.insert("", 0, values=(e["t"], e["online"], e["down"], e["up"],
                                               e["ext"], e["ev"]))
            kids = self.hist_tv.get_children()
            for k in kids[300:]:
                self.hist_tv.delete(k)
        except Exception:
            pass

    def export_history(self):
        header = ["Zeit", "Internet", "Downstream", "Upstream", "Externe IP",
                  "Verbunden seit", "Ereignis"]
        rows = [[e.get("t"), e.get("online"), e.get("down"), e.get("up"), e.get("ext"),
                 e.get("uptime"), e.get("ev")] for e in self.hist]
        _export_rows("Speedport - Verbindungs-Historie", header, rows,
                     "Speedport_Historie", lambda s: self.status_var.set(s))

    def clear_history(self):
        if not messagebox.askyesno(APP_NAME, "Verbindungs-Historie wirklich loeschen?"):
            return
        self.hist = []
        self._hist_save()
        self.hist_tv.delete(*self.hist_tv.get_children())

    # ---- Auto-Poll / Persistenz ----
    def _schedule_auto(self):
        if self._auto_after is not None:
            try:
                self.after_cancel(self._auto_after)
            except Exception:
                pass
            self._auto_after = None
        try:
            iv = int(self.poll_var.get())
        except Exception:
            iv = 0
        if iv > 0:
            self._auto_after = self.after(iv * 1000, self._auto_tick)

    def _auto_tick(self):
        if HAVE_SPEEDPORT and self.ip_var.get().strip() and self.pw_var.get():
            self.do_poll()
        self._schedule_auto()

    def save_state(self):
        try:
            _old_iv = (getattr(self, "cfg", None) or {}).get("poll_interval")
            # v1.8.0: vorhandene Keys erhalten (update statt Neuaufbau)
            if not isinstance(getattr(self, "cfg", None), dict):
                self.cfg = {}
            self.cfg.update({
                "ip": self.ip_var.get().strip(),
                "password": self.pw_var.get(),
                "poll_interval": int(self.poll_var.get()) if self.poll_var.get().isdigit() else 30,
            })
            sp2_save_config(self.cfg)
            # v1.9.3: Countdown nur bei geaendertem Intervall neu starten (sonst
            # verhindert haeufiges Reiter-Wechseln den Auto-Poll)
            if self.cfg.get("poll_interval") != _old_iv:
                self._schedule_auto()
        except Exception:
            pass


# ============================================================================


# ============================================================================
#  MODUL 11  -  SPEEDTEST  (Internet-Geschwindigkeit, so genau wie moeglich)
#  Messkern 1: Cloudflare-Speedtest (speed.cloudflare.com, naechster Standort
#              per Anycast) - mehrere parallele HTTPS-Verbindungen, Anlaufphase
#              (TCP-Slow-Start) wird ausgeblendet, Messung im eingeschwungenen
#              Zustand, Latenz/Jitter im Leerlauf und unter Last.
#  Messkern 2: Ookla Speedtest CLI (speedtest.exe, falls vorhanden) - offizielle
#              Ookla-Messung inkl. Paketverlust, JSON-Ausgabe.
# ============================================================================
# ============================================================================
import ssl as _ssl
import http.client as _httpc
import subprocess as _subp
import shutil as _shutil
import statistics as _stats

ST_DEF_BASE = "https://speed.cloudflare.com"
ST_DOWN_CHUNK = 25 * 1000 * 1000          # Bytes je Download-Anfrage
ST_UP_CHUNK = 25 * 1000 * 1000            # Bytes je Upload-Anfrage
ST_BUF = 256 * 1024                       # Lese-/Sendepuffer


def st_config_path():
    return os.path.join(_base_dir(), "speedtest_config.json")


def st_history_path():
    return os.path.join(_base_dir(), "speedtest_verlauf.csv")


def st_fmt_rate(mbit):
    if mbit is None:
        return "-"
    if mbit >= 1000:
        return "%.2f Gbit/s" % (mbit / 1000.0)
    if mbit >= 100:
        return "%.0f Mbit/s" % mbit
    return "%.1f Mbit/s" % mbit


def st_find_ookla():
    """Pfad zu speedtest.exe (Ookla CLI) neben der EXE/dem Skript oder im PATH."""
    for name in ("speedtest.exe", "speedtest"):
        p = os.path.join(_base_dir(), name)
        if os.path.isfile(p):
            return p
    p = _shutil.which("speedtest")
    if p and "speedtest-cli" not in os.path.basename(p).lower():
        return p
    return None


class SpeedTestEngine(object):
    """Mehrstrom-HTTP-Messung gegen speed.cloudflare.com (oder kompatiblen Server).
    Alle Ergebnisse in Mbit/s (1 Mbit = 1 000 000 bit), Nutzdaten ohne TCP/IP-Overhead."""

    def __init__(self, base=ST_DEF_BASE, streams=8, duration=15.0, warmup=2.0,
                 log=None, on_sample=None, on_phase=None):
        u = _urlsplit(base)
        self.https = (u.scheme or "https") == "https"
        self.host = u.hostname or "speed.cloudflare.com"
        self.port = u.port or (443 if self.https else 80)
        self.streams = max(1, int(streams))
        self.duration = max(4.0, float(duration))
        self.warmup = max(0.5, float(warmup))
        self.log = log or (lambda s: None)
        self.on_sample = on_sample or (lambda phase, t, mbit: None)
        self.on_phase = on_phase or (lambda phase, text: None)
        self.stop_evt = threading.Event()
        self._ctx = _ssl.create_default_context() if self.https else None
        self._socks = []
        self._socks_lock = threading.Lock()

    # ---- Verbindungen ----------------------------------------------------
    def _conn(self, timeout=10):
        if self.https:
            c = _httpc.HTTPSConnection(self.host, self.port, timeout=timeout, context=self._ctx)
        else:
            c = _httpc.HTTPConnection(self.host, self.port, timeout=timeout)
        return c

    def _headers(self):
        return {"User-Agent": "StudioControlApp-Speedtest/%s" % VERSION,
                "Accept": "*/*", "Referer": "https://speed.cloudflare.com/"}

    def _track(self, conn):
        with self._socks_lock:
            self._socks.append(conn)

    def _close_all(self):
        with self._socks_lock:
            for c in self._socks:
                try:
                    if c.sock is not None:
                        c.sock.close()
                except Exception:
                    pass
                try:
                    c.close()
                except Exception:
                    pass
            self._socks = []

    def cancel(self):
        self.stop_evt.set()
        self._close_all()

    # ---- Standort / Server -------------------------------------------------
    def meta(self):
        info = {}
        try:
            c = self._conn(6)
            c.request("GET", "/meta", headers=self._headers())
            r = c.getresponse()
            body = r.read()
            if r.status == 200:
                d = json.loads(body.decode("utf-8", "replace"))
                info = {"ip": d.get("clientIp", ""), "isp": d.get("asOrganization", ""),
                        "asn": d.get("asn", ""), "colo": d.get("colo", ""),
                        "city": d.get("city", ""), "country": d.get("country", "")}
            c.close()
        except Exception:
            pass
        if not info.get("colo"):
            try:
                c = self._conn(6)
                c.request("GET", "/cdn-cgi/trace", headers=self._headers())
                r = c.getresponse()
                txt = r.read().decode("utf-8", "replace")
                c.close()
                kv = dict(line.split("=", 1) for line in txt.splitlines() if "=" in line)
                info.update({"ip": kv.get("ip", info.get("ip", "")), "colo": kv.get("colo", ""),
                             "country": kv.get("loc", info.get("country", ""))})
            except Exception:
                pass
        return info

    # ---- Latenz ------------------------------------------------------------
    @staticmethod
    def _server_ms(resp):
        """Serverzeit aus 'Server-Timing: cfRequestDuration;dur=1.23' (ms) - wird abgezogen."""
        st = resp.getheader("Server-Timing") or ""
        m = re.search(r"dur=([0-9.]+)", st)
        try:
            return float(m.group(1)) if m else 0.0
        except Exception:
            return 0.0

    def latency(self, count=20, stop=None):
        """Leerlauf-Latenz: Anfragen ueber EINE gehaltene Verbindung (keine
        Verbindungsaufbau-Zeit) -> Liste der RTTs in ms."""
        stop = stop or self.stop_evt
        out = []
        c = self._conn(6)
        self._track(c)
        try:
            for i in range(count + 1):
                if stop.is_set():
                    break
                t0 = time.perf_counter()
                c.request("GET", "/__down?bytes=0", headers=self._headers())
                r = c.getresponse()
                r.read()
                rtt = (time.perf_counter() - t0) * 1000.0 - self._server_ms(r)
                if i > 0:                          # erste Anfrage = Verbindungsaufbau
                    out.append(max(0.0, rtt))
                time.sleep(0.05)
        finally:
            try:
                c.close()
            except Exception:
                pass
        return out

    def _latency_probe(self, results, stop):
        """Latenz unter Last (Bufferbloat): alle 0,25 s eine Messung."""
        try:
            c = self._conn(6)
            self._track(c)
            first = True
            while not stop.is_set():
                t0 = time.perf_counter()
                c.request("GET", "/__down?bytes=0", headers=self._headers())
                r = c.getresponse()
                r.read()
                rtt = (time.perf_counter() - t0) * 1000.0 - self._server_ms(r)
                if not first:
                    results.append(max(0.0, rtt))
                first = False
                stop.wait(0.25)
        except Exception:
            pass

    # ---- Durchsatz -----------------------------------------------------------
    def _down_worker(self, idx, counters, stop, errors):
        buf = bytearray(ST_BUF)
        mv = memoryview(buf)
        while not stop.is_set():
            c = None
            try:
                c = self._conn(10)
                self._track(c)
                c.request("GET", "/__down?bytes=%d" % ST_DOWN_CHUNK, headers=self._headers())
                r = c.getresponse()
                if r.status != 200:
                    errors.append("HTTP %s" % r.status)
                    stop.wait(0.5)
                    continue
                while not stop.is_set():
                    n = r.readinto(mv)
                    if not n:
                        break
                    counters[idx] += n
            except Exception as e:
                if not stop.is_set():
                    errors.append(str(e) or type(e).__name__)
                    stop.wait(0.3)
            finally:
                if c is not None:
                    try:
                        c.close()
                    except Exception:
                        pass

    def _up_worker(self, idx, counters, stop, errors):
        payload = os.urandom(ST_BUF)       # nicht komprimierbar
        while not stop.is_set():
            c = None
            try:
                c = self._conn(10)
                self._track(c)
                c.putrequest("POST", "/__up")
                for k, v in self._headers().items():
                    c.putheader(k, v)
                c.putheader("Content-Type", "application/octet-stream")
                c.putheader("Content-Length", str(ST_UP_CHUNK))
                c.endheaders()
                sent = 0
                while sent < ST_UP_CHUNK and not stop.is_set():
                    part = payload if ST_UP_CHUNK - sent >= ST_BUF else payload[:ST_UP_CHUNK - sent]
                    c.sock.sendall(part)
                    sent += len(part)
                    counters[idx] += len(part)
                if not stop.is_set():
                    r = c.getresponse()
                    r.read()
                    if r.status >= 400:
                        errors.append("HTTP %s" % r.status)
            except Exception as e:
                if not stop.is_set():
                    errors.append(str(e) or type(e).__name__)
                    stop.wait(0.3)
            finally:
                if c is not None:
                    try:
                        c.close()
                    except Exception:
                        pass

    def throughput(self, phase):
        """phase 'down' oder 'up' -> dict(mbit, peak, p90, samples, loaded_ms, errors)."""
        stop = threading.Event()
        counters = [0] * self.streams
        errors = []
        loaded = []
        worker = self._down_worker if phase == "down" else self._up_worker
        ths = [threading.Thread(target=worker, args=(i, counters, stop, errors), daemon=True)
               for i in range(self.streams)]
        probe = threading.Thread(target=self._latency_probe, args=(loaded, stop), daemon=True)
        t_start = time.perf_counter()
        for t in ths:
            t.start()
        probe.start()
        samples = []                         # (t, Mbit/s) je 100 ms
        last_t, last_b = t_start, 0
        base_t = base_b = None
        try:
            while True:
                if self.stop_evt.wait(0.1):
                    break
                now = time.perf_counter()
                tot = sum(counters)
                dt_ = now - last_t
                if dt_ > 0:
                    mbit = (tot - last_b) * 8 / dt_ / 1e6
                    samples.append((now - t_start, mbit))
                    self.on_sample(phase, now - t_start, mbit)
                last_t, last_b = now, tot
                el = now - t_start
                if base_t is None and el >= self.warmup:
                    base_t, base_b = now, tot          # Ende der Anlaufphase
                if el >= self.duration + self.warmup:
                    break
        finally:
            stop.set()
            end_t, end_b = time.perf_counter(), sum(counters)
            self._close_all()
            for t in ths:
                t.join(timeout=2)
            probe.join(timeout=2)
        if base_t is None or end_t - base_t <= 0.5:
            return {"mbit": None, "errors": errors, "samples": samples, "loaded_ms": None,
                    "peak": None, "p90": None, "bytes": end_b}
        steady = [m for (t, m) in samples if t >= self.warmup]
        p90 = None
        if len(steady) >= 5:
            srt = sorted(steady)
            p90 = srt[int(0.9 * (len(srt) - 1))]
        return {"mbit": (end_b - base_b) * 8 / (end_t - base_t) / 1e6,
                "peak": max(steady) if steady else None, "p90": p90, "samples": samples,
                "loaded_ms": _stats.median(loaded) if loaded else None,
                "errors": errors, "bytes": end_b}

    def run(self, do_down=True, do_up=True):
        res = {"engine": "Cloudflare", "time": time.strftime("%Y-%m-%d %H:%M:%S")}
        self.on_phase("meta", "Server ermitteln ...")
        meta = self.meta()
        res["server"] = ("%s %s" % (meta.get("colo", ""), meta.get("city", ""))).strip() or self.host
        res["isp"] = meta.get("isp", "")
        res["ip"] = meta.get("ip", "")
        self.on_phase("ping", "Latenz messen ...")
        lat = self.latency(20)
        if self.stop_evt.is_set():
            return None
        if not lat:
            raise RuntimeError("keine Latenzmessung moeglich (Server nicht erreichbar?)")
        res["ping"] = _stats.median(lat)
        res["ping_min"] = min(lat)
        res["jitter"] = (sum(abs(a - b) for a, b in zip(lat[1:], lat[:-1])) / (len(lat) - 1)
                         if len(lat) > 1 else 0.0)
        if do_down:
            self.on_phase("down", "Download (%d Verbindungen) ..." % self.streams)
            d = self.throughput("down")
            if self.stop_evt.is_set():
                return None
            res.update(down=d["mbit"], down_peak=d["peak"], down_p90=d["p90"],
                       ping_down=d["loaded_ms"], down_err=d["errors"][:3])
        if do_up:
            self.on_phase("up", "Upload (%d Verbindungen) ..." % self.streams)
            u = self.throughput("up")
            if self.stop_evt.is_set():
                return None
            res.update(up=u["mbit"], up_peak=u["peak"], up_p90=u["p90"],
                       ping_up=u["loaded_ms"], up_err=u["errors"][:3])
        return res


def st_run_ookla(exe, server_id="", log=None, proc_holder=None):
    """Ookla Speedtest CLI ausfuehren -> Ergebnis-dict im gleichen Format."""
    cmd = [exe, "--accept-license", "--accept-gdpr", "-f", "json", "-p", "no"]
    if server_id:
        cmd += ["-s", str(server_id)]
    kw = {}
    if os.name == "nt":
        kw["creationflags"] = 0x08000000          # CREATE_NO_WINDOW
    p = _subp.Popen(cmd, stdout=_subp.PIPE, stderr=_subp.PIPE, **kw)
    if proc_holder is not None:
        proc_holder.append(p)
    out, err = p.communicate(timeout=180)
    if p.returncode != 0:
        raise RuntimeError("Ookla CLI Fehler %s: %s" % (p.returncode, (err or out).decode("utf-8", "replace")[:300]))
    d = None
    for line in out.decode("utf-8", "replace").splitlines():
        line = line.strip()
        if line.startswith("{") and '"type":"result"' in line.replace(" ", ""):
            d = json.loads(line)
    if d is None:
        d = json.loads(out.decode("utf-8", "replace").strip().splitlines()[-1])
    srv = d.get("server", {}) or {}
    ping = d.get("ping", {}) or {}
    res = {"engine": "Ookla", "time": time.strftime("%Y-%m-%d %H:%M:%S"),
           "server": "%s (%s)" % (srv.get("name", ""), srv.get("location", "")),
           "isp": d.get("isp", ""), "ip": (d.get("interface", {}) or {}).get("externalIp", ""),
           "ping": ping.get("latency"), "ping_min": ping.get("low"), "jitter": ping.get("jitter"),
           "down": (d.get("download", {}) or {}).get("bandwidth", 0) * 8 / 1e6,
           "up": (d.get("upload", {}) or {}).get("bandwidth", 0) * 8 / 1e6,
           "ping_down": ((d.get("download", {}) or {}).get("latency", {}) or {}).get("iqm"),
           "ping_up": ((d.get("upload", {}) or {}).get("latency", {}) or {}).get("iqm"),
           "loss": d.get("packetLoss"), "url": (d.get("result", {}) or {}).get("url", "")}
    return res


class SpeedtestModule(ttk.Frame):
    """Layer: Internet-Geschwindigkeit messen."""

    HIST_COLS = ["Zeit", "Messung", "Server", "Ping", "Jitter", "Download", "Upload",
                 "Ping Last", "Verlust"]

    def status_targets(self):
        return [("1.1.1.1", 443)]

    def __init__(self, parent):
        super().__init__(parent)
        self.cfg = self._load_cfg()
        self.ui_q = queue.Queue()
        self.engine = None
        self.running = False
        self._ookla_proc = []
        self.samples = {"down": [], "up": []}
        self._auto_after = None
        self.ookla = st_find_ookla()
        self._build()
        self._load_history()
        self._pump()
        self._schedule_auto()

    # ---- Grundlagen ----
    def _pump(self):
        while True:
            try:
                fn = self.ui_q.get_nowait()
            except queue.Empty:
                break
            try:
                fn()
            except Exception as exc:
                print("[UI] Callback-Fehler in SpeedtestModule: %s" % exc)
        self.after(80, self._pump)

    def ui(self, fn):
        self.ui_q.put(fn)

    def _load_cfg(self):
        d = {"engine": "Cloudflare", "streams": 8, "duration": 15, "auto": False,
             "interval": 60, "base": ST_DEF_BASE, "ookla_server": ""}
        try:
            with open(st_config_path(), "r", encoding="utf-8") as f:
                d.update(json.load(f))
        except Exception:
            pass
        return d

    def save_state(self):
        try:
            self.cfg.update({
                "engine": self.engine_var.get(),
                "streams": int(self.streams_var.get()),
                "duration": int(self.dur_var.get()),
                "auto": bool(self.auto_var.get()),
                "interval": int(self.int_var.get()),
                "ookla_server": self.srv_var.get().strip(),
            })
            with open(st_config_path(), "w", encoding="utf-8") as f:
                json.dump(self.cfg, f, indent=2)
        except Exception:
            pass

    # ---- Oberflaeche ----
    def _build(self):
        F = APPLE.get("font", "Segoe UI")
        # Ergebnis-Kacheln (iOS-Stil: grosse Zahlen)
        tiles = ttk.LabelFrame(self, text="Ergebnis")
        tiles.pack(fill="x", padx=8, pady=6)
        self.val = {}
        spec = [("down", "Download", "Mbit/s", APPLE["blue"]), ("up", "Upload", "Mbit/s", APPLE["purple"]),
                ("ping", "Ping", "ms", APPLE["green"]), ("jitter", "Jitter", "ms", APPLE["orange"])]
        for i, (k, lab, unit, col) in enumerate(spec):
            f = ttk.Frame(tiles)
            f.grid(row=0, column=i, padx=10, pady=(4, 8), sticky="w")
            tiles.columnconfigure(i, weight=1)
            ttk.Label(f, text=lab, style="Dim.TLabel").pack(anchor="w")
            v = tk.StringVar(value="-")
            self.val[k] = v
            tk.Label(f, textvariable=v, font=(F, 26, "bold"), fg=col, bg=APPLE["card"]).pack(anchor="w")
            ttk.Label(f, text=unit, style="Dim.TLabel").pack(anchor="w")
        self.detail_var = tk.StringVar(value="Noch keine Messung.")
        ttk.Label(tiles, textvariable=self.detail_var, style="Dim.TLabel", wraplength=700,
                  justify="left").grid(row=1, column=0, columnspan=4, sticky="w", padx=10, pady=(0, 8))

        # Live-Kurve
        gf = ttk.LabelFrame(self, text="Verlauf der Messung")
        gf.pack(fill="x", padx=8, pady=6)
        self.graph = tk.Canvas(gf, width=720, height=170, bg=APPLE["card"], highlightthickness=0)
        self.graph.pack(fill="x", padx=8, pady=6)
        self.graph.bind("<Configure>", lambda e: self._draw_graph())

        # Steuerung
        cf = ttk.LabelFrame(self, text="Messung")
        cf.pack(fill="x", padx=8, pady=6)
        row = ttk.Frame(cf)
        row.pack(fill="x", padx=4, pady=4)
        self.btn_start = ttk.Button(row, text="Messung starten", style="Accent.TButton",
                                    command=self.start)
        self.btn_start.pack(side="left", padx=4)
        self.btn_stop = ttk.Button(row, text="Abbrechen", style="Danger.TButton",
                                   command=self.stop, state="disabled")
        self.btn_stop.pack(side="left", padx=4)
        self.phase_var = tk.StringVar(value="Bereit")
        ttk.Label(row, textvariable=self.phase_var, style="Acc.TLabel").pack(side="left", padx=10)

        opt = ttk.Frame(cf)
        opt.pack(fill="x", padx=4, pady=(0, 6))
        ttk.Label(opt, text="Messverfahren").grid(row=0, column=0, sticky="e", padx=4, pady=3)
        engines = ["Cloudflare (eingebaut)"] + (["Ookla Speedtest CLI"] if self.ookla else [])
        self.engine_var = tk.StringVar(value=self.cfg.get("engine", "Cloudflare"))
        if self.engine_var.get() not in engines:
            self.engine_var.set(engines[0])
        ttk.Combobox(opt, textvariable=self.engine_var, values=engines, state="readonly",
                     width=24).grid(row=0, column=1, sticky="w", padx=4)
        ttk.Label(opt, text="Verbindungen").grid(row=0, column=2, sticky="e", padx=4)
        self.streams_var = tk.IntVar(value=int(self.cfg.get("streams", 8)))
        ttk.Spinbox(opt, from_=1, to=32, width=5, textvariable=self.streams_var).grid(
            row=0, column=3, sticky="w", padx=4)
        ttk.Label(opt, text="Dauer je Richtung (s)").grid(row=1, column=0, sticky="e", padx=4, pady=3)
        self.dur_var = tk.IntVar(value=int(self.cfg.get("duration", 15)))
        ttk.Spinbox(opt, from_=5, to=60, width=5, textvariable=self.dur_var).grid(
            row=1, column=1, sticky="w", padx=4)
        ttk.Label(opt, text="Ookla-Server-ID").grid(row=1, column=2, sticky="e", padx=4)
        self.srv_var = tk.StringVar(value=self.cfg.get("ookla_server", ""))
        ttk.Entry(opt, textvariable=self.srv_var, width=10).grid(row=1, column=3, sticky="w", padx=4)
        self.auto_var = tk.BooleanVar(value=bool(self.cfg.get("auto", False)))
        ttk.Checkbutton(opt, text="Automatisch wiederholen alle", variable=self.auto_var,
                        command=self._schedule_auto).grid(row=2, column=0, columnspan=2, sticky="w", padx=4)
        self.int_var = tk.IntVar(value=int(self.cfg.get("interval", 60)))
        sp = ttk.Spinbox(opt, from_=5, to=1440, width=6, textvariable=self.int_var,
                         command=self._schedule_auto)
        sp.grid(row=2, column=2, sticky="w", padx=4)
        ttk.Label(opt, text="Minuten").grid(row=2, column=3, sticky="w", padx=4)
        hint = ("Fuer genaue Werte: per LAN-Kabel messen, andere Downloads/Streams pausieren, "
                "mehrmals messen. Ookla CLI: speedtest.exe neben die EXE legen (kostenlos bei "
                "speedtest.net/apps/cli).") if not self.ookla else (
                "Ookla Speedtest CLI gefunden: %s" % self.ookla)
        ttk.Label(cf, text=hint, style="Dim.TLabel", wraplength=700, justify="left").pack(
            anchor="w", padx=8, pady=(0, 6))

        # Verlauf
        hf = ttk.LabelFrame(self, text="Bisherige Messungen")
        hf.pack(fill="both", expand=True, padx=8, pady=6)
        bar = ttk.Frame(hf)
        bar.pack(fill="x", padx=4, pady=4)
        ttk.Button(bar, text="CSV exportieren", command=self.export_csv).pack(side="left", padx=4)
        ttk.Button(bar, text="Verlauf leeren", command=self.clear_history).pack(side="left", padx=4)
        self.avg_var = tk.StringVar(value="")
        ttk.Label(bar, textvariable=self.avg_var, style="Dim.TLabel").pack(side="left", padx=10)
        widths = [142, 74, 104, 46, 46, 74, 66, 66, 50]
        self.tv = ttk.Treeview(hf, columns=self.HIST_COLS, show="headings", height=7)
        for i, (c, w) in enumerate(zip(self.HIST_COLS, widths)):
            self.tv.heading(c, text=c, anchor="w" if i < 3 else "e")
            self.tv.column(c, width=w, minwidth=40, anchor="w" if i < 3 else "e")
        vs = ttk.Scrollbar(hf, orient="vertical", command=self.tv.yview)
        self.tv.configure(yscrollcommand=vs.set)
        vs.pack(side="right", fill="y")
        self.tv.pack(fill="both", expand=True, padx=4, pady=(0, 6))

        lf = ttk.LabelFrame(self, text="Log")
        lf.pack(fill="x", padx=8, pady=6)
        self.log_txt = ScrolledText(lf, height=5, font=("Consolas", 9), wrap="word")
        self.log_txt.configure(bg=THEME["input"], fg=THEME["ink"], insertbackground=THEME["ink"],
                               relief="flat", highlightthickness=0)
        self.log_txt.pack(fill="x", padx=4, pady=4)

    def log(self, s):
        def f():
            self.log_txt.insert("end", time.strftime("[%H:%M:%S] ") + s + "\n")
            self.log_txt.see("end")
        self.ui(f)

    # ---- Kurve ----
    def _draw_graph(self):
        cv = self.graph
        cv.delete("all")
        w = max(200, cv.winfo_width())
        h = int(cv.cget("height"))
        pad_l, pad_b, pad_t = 46, 18, 20
        pts = self.samples["down"] + self.samples["up"]
        # Skala ohne Anlaufphase: beim Upload fuellt sich zuerst nur der lokale Sendepuffer
        # (Scheinspitze), die wird oben abgeschnitten statt die Kurve platt zu druecken.
        steady = [m for (t, m, _p) in pts if t >= 1.0]
        vmax = max((steady or [m for (_t, m, _p) in pts]) + [10.0]) * 1.1
        # schoene Skala
        step = 10 ** int(math.floor(math.log10(vmax)))
        top = math.ceil(vmax / step) * step
        if top / step < 3:
            step = step / 2.0
        for i in range(0, int(top / step) + 1):
            v = i * step
            y = h - pad_b - (h - pad_b - pad_t) * v / top
            cv.create_line(pad_l, y, w - 6, y, fill=APPLE["sep"])
            cv.create_text(pad_l - 6, y, text=("%g" % v), anchor="e", fill=APPLE["label2"],
                           font=(APPLE.get("font", "Segoe UI"), 8))
        dur = float(self.dur_var.get() or 15) + 2.0
        total = dur * 2
        for phase, col, off in (("down", APPLE["blue"], 0.0), ("up", APPLE["purple"], dur)):
            seq = [(t + off, m) for (t, m, _p) in self.samples[phase]]
            if len(seq) < 2:
                continue
            coords = []
            for (t, m) in seq:
                x = pad_l + (w - 6 - pad_l) * min(1.0, t / total)
                y = h - pad_b - (h - pad_b - pad_t) * min(m, top) / top
                coords += [x, y]
            cv.create_line(*coords, fill=col, width=2, smooth=True)
        cv.create_text(pad_l + 4, h - 4, anchor="sw", text="Download", fill=APPLE["blue"],
                       font=(APPLE.get("font", "Segoe UI"), 8, "bold"))
        cv.create_text(pad_l + (w - pad_l) / 2, h - 4, anchor="sw", text="Upload",
                       fill=APPLE["purple"], font=(APPLE.get("font", "Segoe UI"), 8, "bold"))
        cv.create_text(6, 3, anchor="nw", text="Mbit/s", fill=APPLE["label2"],
                       font=(APPLE.get("font", "Segoe UI"), 8))

    # ---- Ablauf ----
    def start(self):
        if self.running:
            return
        self.save_state()
        self.running = True
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.samples = {"down": [], "up": []}
        for k in self.val:
            self.val[k].set("-")
        self._draw_graph()
        use_ookla = self.engine_var.get().startswith("Ookla") and self.ookla
        streams = max(1, min(32, int(self.streams_var.get() or 8)))
        dur = max(5, min(60, int(self.dur_var.get() or 15)))
        self._ookla_proc = []
        if not use_ookla:
            def on_sample(phase, t, mbit):
                self.ui(lambda: self._add_sample(phase, t, mbit))

            def on_phase(phase, text):
                self.ui(lambda: self.phase_var.set(text))
            self.engine = SpeedTestEngine(self.cfg.get("base", ST_DEF_BASE), streams, dur,
                                          log=self.log, on_sample=on_sample, on_phase=on_phase)

        def work():
            try:
                if use_ookla:
                    self.ui(lambda: self.phase_var.set("Ookla Speedtest laeuft (ca. 30 s) ..."))
                    res = st_run_ookla(self.ookla, self.srv_var.get().strip(), self.log,
                                       self._ookla_proc)
                else:
                    res = self.engine.run()
                self.ui(lambda: self._done(res, None))
            except Exception as e:
                msg = str(e) or type(e).__name__
                self.ui(lambda: self._done(None, msg))
        threading.Thread(target=work, daemon=True).start()

    def _add_sample(self, phase, t, mbit):
        self.samples[phase].append((t, mbit, phase))
        key = "down" if phase == "down" else "up"
        self.val[key].set(("%.0f" % mbit) if mbit >= 100 else ("%.1f" % mbit))
        self._draw_graph()

    def stop(self):
        if self.engine is not None:
            self.engine.cancel()
        for p in self._ookla_proc:
            try:
                p.kill()
            except Exception:
                pass
        self.phase_var.set("Abgebrochen")

    def _done(self, res, err):
        self.running = False
        self.btn_start.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        if err:
            self.phase_var.set("Fehler")
            self.log("Messung fehlgeschlagen: %s" % err)
            self.detail_var.set("Fehler: %s" % err)
            self._schedule_auto()   # Dauermessung laeuft nach Netzfehler weiter
            return
        if res is None:
            self.log("Messung abgebrochen.")
            return
        f1 = lambda v: "-" if v is None else ("%.0f" % v if v >= 100 else "%.1f" % v)
        self.val["down"].set(f1(res.get("down")))
        self.val["up"].set(f1(res.get("up")))
        self.val["ping"].set("-" if res.get("ping") is None else "%.1f" % res["ping"])
        self.val["jitter"].set("-" if res.get("jitter") is None else "%.1f" % res["jitter"])
        parts = ["%s, Server %s" % (res.get("engine"), res.get("server") or "-")]
        if res.get("isp"):
            parts.append("Anbieter %s" % res["isp"])
        if res.get("ping_down") is not None or res.get("ping_up") is not None:
            parts.append("Ping unter Last: Download %s ms / Upload %s ms" % (
                "-" if res.get("ping_down") is None else "%.0f" % res["ping_down"],
                "-" if res.get("ping_up") is None else "%.0f" % res["ping_up"]))
        if res.get("down_p90"):
            parts.append("90%%-Wert: Down %s / Up %s, Spitze %s / %s" % (
                st_fmt_rate(res.get("down_p90")), st_fmt_rate(res.get("up_p90")),
                st_fmt_rate(res.get("down_peak")), st_fmt_rate(res.get("up_peak"))))
        if res.get("loss") is not None:
            parts.append("Paketverlust %.1f %%" % res["loss"])
        if res.get("url"):
            parts.append(res["url"])
        errs = (res.get("down_err") or []) + (res.get("up_err") or [])
        if errs:
            parts.append("Hinweise: %s" % "; ".join(errs[:3]))
        self.detail_var.set("  |  ".join(parts))
        self.phase_var.set("Fertig %s" % time.strftime("%H:%M"))
        self.log("Ergebnis: Down %s, Up %s, Ping %s ms, Jitter %s ms" % (
            st_fmt_rate(res.get("down")), st_fmt_rate(res.get("up")),
            self.val["ping"].get(), self.val["jitter"].get()))
        self._add_history(res)
        self._schedule_auto()

    # ---- Verlauf ----
    def _row(self, res):
        g = lambda k, f: "" if res.get(k) is None else f % res[k]
        pl = [x for x in (res.get("ping_down"), res.get("ping_up")) if x is not None]
        return [res.get("time", ""), res.get("engine", ""), res.get("server", ""),
                g("ping", "%.1f"), g("jitter", "%.1f"), g("down", "%.1f"), g("up", "%.1f"),
                ("%.0f" % max(pl)) if pl else "", g("loss", "%.1f")]

    def _add_history(self, res):
        row = self._row(res)
        self.tv.insert("", 0, values=row)
        try:
            new = not os.path.exists(st_history_path())
            with open(st_history_path(), "a", encoding="utf-8-sig", newline="") as f:
                if new:
                    f.write(";".join(self.HIST_COLS) + "\n")
                f.write(";".join(str(x).replace(";", ",") for x in row) + "\n")
        except Exception as e:
            self.log("Verlauf nicht gespeichert: %s" % e)
        self._update_avg()

    def _load_history(self):
        try:
            with open(st_history_path(), "r", encoding="utf-8-sig") as f:
                lines = [ln.rstrip("\n") for ln in f if ln.strip()]
            for ln in lines[1:][-200:]:
                self.tv.insert("", 0, values=ln.split(";"))
        except Exception:
            pass
        self._update_avg()

    def _update_avg(self):
        downs, ups = [], []
        for iid in self.tv.get_children()[:20]:
            vals = self.tv.item(iid, "values")
            try:
                downs.append(float(vals[5]))
                ups.append(float(vals[6]))
            except Exception:
                pass
        if downs:
            self.avg_var.set("Mittel der letzten %d: Down %s, Up %s" % (
                len(downs), st_fmt_rate(sum(downs) / len(downs)),
                st_fmt_rate(sum(ups) / len(ups)) if ups else "-"))
        else:
            self.avg_var.set("")

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            initialfile="Speedtest_%s.csv" % time.strftime("%Y%m%d"),
                                            filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                f.write(";".join(self.HIST_COLS) + "\n")
                for iid in reversed(self.tv.get_children()):
                    f.write(";".join(str(x) for x in self.tv.item(iid, "values")) + "\n")
            self.log("Exportiert: %s" % path)
        except Exception as e:
            messagebox.showerror(APP_NAME, "Export fehlgeschlagen:\n%s" % e)

    def clear_history(self):
        if not messagebox.askyesno(APP_NAME, "Alle gespeicherten Messungen loeschen?"):
            return
        self.tv.delete(*self.tv.get_children())
        try:
            os.remove(st_history_path())
        except Exception:
            pass
        self._update_avg()

    # ---- automatische Wiederholung ----
    def _schedule_auto(self):
        if self._auto_after is not None:
            try:
                self.after_cancel(self._auto_after)
            except Exception:
                pass
            self._auto_after = None
        try:
            on = bool(self.auto_var.get())
            mins = max(5, int(self.int_var.get()))
        except Exception:
            return
        if on:
            self._auto_after = self.after(mins * 60 * 1000, self._auto_tick)

    def _auto_tick(self):
        self._auto_after = None
        if not self.running:
            self.log("Automatische Messung ...")
            self.start()
        else:
            self._schedule_auto()

    def shutdown(self):
        self.save_state()
        if self._auto_after is not None:
            try:
                self.after_cancel(self._auto_after)
            except Exception:
                pass
            self._auto_after = None
        self.stop()


# ============================================================================
#  HAUPTFENSTER  -  Ein Notebook, ein Layer pro Geraet
# ============================================================================
# ============================================================================
# ---------------------------------------------------------------------------
# v1.11.0  ADRESSEN SOFORT UEBERNEHMEN + UEBERSICHT
#  - watch_addr(): beobachtet IP-/Port-Felder eines Layers. Nach Enter, Verlassen
#    des Feldes oder 2 s Tipp-Pause wird die neue Adresse gespeichert und der Layer
#    verbindet sich neu bzw. fragt das Geraet neu ab (kein Neustart mehr noetig).
#  - run_bg(): Arbeit im Hintergrund-Thread, Ergebnis kommt im Tk-Thread an.
#  - Toast-Meldungen unten im Fenster, Erreichbarkeits-Pruefung aller Geraete,
#    Statuspunkte in der Seitenleiste, Seite "Uebersicht".
# ---------------------------------------------------------------------------
_UIQ = queue.Queue()        # (callback, result, error) aus Hintergrund-Threads
_STUDIO = [None]            # Referenz auf das Hauptfenster (StudioApp)
_IPV4_RE = re.compile(r"^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$")
_HOST_RE = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9\-]{0,62})(\.[A-Za-z0-9\-]{1,63})*$")


def addr_clean(text):
    """'http://192.168.1.5/' -> '192.168.1.5' (Schema, Pfad, Leerzeichen weg)."""
    t = (text or "").strip()
    t = re.sub(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://", "", t)
    t = t.split("/")[0].strip().strip("#").strip()
    return t


def addr_valid(text):
    t = addr_clean(text)
    if not t:
        return False
    m = _IPV4_RE.match(t)
    if m:
        return all(0 <= int(g) <= 255 for g in m.groups())
    if re.match(r"^[\d.]+$", t):          # nur Ziffern/Punkte, aber keine gueltige IPv4
        return False
    return bool(_HOST_RE.match(t))


def port_of(text, default):
    try:
        p = int(str(text).strip())
        return p if 0 < p < 65536 else default
    except Exception:
        return default


def run_bg(fn, done=None):
    """fn() laeuft im Thread; done(result, error) danach im Tk-Thread."""
    def work():
        try:
            res, err = fn(), None
        except Exception as exc:
            res, err = None, exc
        if done is not None:
            _UIQ.put((done, res, err))
    threading.Thread(target=work, daemon=True).start()


def studio_toast(text, kind="info"):
    app = _STUDIO[0]
    if app is not None:
        try:
            app.toast(text, kind)
        except Exception:
            pass


def studio_recheck(mod, delay=1500):
    app = _STUDIO[0]
    if app is not None:
        try:
            app.mark_wait(mod)          # alter Status gilt nicht mehr
            app.after(delay, lambda: app.check_module(mod))
        except Exception:
            pass


def when_idle(mod, fn, flag="_poll_running", tries=40):
    """fn() ausfuehren, sobald eine laufende Abfrage des Layers fertig ist."""
    if getattr(mod, flag, False) and tries > 0:
        mod.after(500, lambda: when_idle(mod, fn, flag, tries - 1))
        return
    fn()


class _AddrWatch(object):
    """Beobachtet Eingabefelder (Adresse + Zugangsdaten) eines Layers."""
    DELAY = 2000

    def __init__(self, owner, addr_widgets, apply_fn, extra_widgets=(), name=""):
        self.owner = owner
        self.addr = list(addr_widgets)
        self.extra = list(extra_widgets)
        self.apply_fn = apply_fn
        self.name = name
        self.job = None
        self.last = self._now()
        for w in self.addr + self.extra:
            w.bind("<Return>", self._fire, add="+")
            w.bind("<KP_Enter>", self._fire, add="+")
            w.bind("<FocusOut>", self._fire, add="+")
        for w in self.addr:
            w.bind("<KeyRelease>", self._typed, add="+")

    def _now(self):
        out = []
        for w in self.addr + self.extra:
            try:
                out.append(w.get().strip())
            except Exception:
                out.append("")
        return tuple(out)

    def sync(self):
        """Programm hat selbst (z.B. per Taste) mit den aktuellen Werten verbunden."""
        self._cancel()
        self.last = self._now()

    def _cancel(self):
        if self.job is not None:
            try:
                self.owner.after_cancel(self.job)
            except Exception:
                pass
            self.job = None

    def _typed(self, event=None):
        if event is not None and event.keysym in ("Return", "KP_Enter", "Tab"):
            return
        self._cancel()
        self.job = self.owner.after(self.DELAY, self._fire)

    def _fire(self, _event=None):
        self._cancel()
        now = self._now()
        if now == self.last:
            return
        bad = [w.get().strip() for w in self.addr[:1]
               if w.get().strip() and not addr_valid(w.get())]
        if bad:
            studio_toast("%s: '%s' ist keine g\u00fcltige Adresse" % (self.name or "Adresse", bad[0]), "bad")
            return
        self.last = now
        try:
            self.apply_fn()
        except Exception as exc:
            studio_toast("%s: %s" % (self.name or "Fehler", _short(exc)), "bad")


def watch_addr(owner, addr_widgets, apply_fn, extra_widgets=(), name=""):
    return _AddrWatch(owner, addr_widgets, apply_fn, extra_widgets, name)


# ---- Erreichbarkeit -------------------------------------------------------
def probe_tcp(host, port, timeout=1.2):
    t0 = time.perf_counter()
    try:
        s = socket.create_connection((host, int(port)), timeout=timeout)
        s.close()
        return True, (time.perf_counter() - t0) * 1000.0, ""
    except ConnectionRefusedError:
        return False, None, "Port %s zu" % port
    except socket.timeout:
        return False, None, "keine Antwort"
    except OSError as exc:
        return False, None, _short(exc)


def probe_ping(host, timeout_ms=1000):
    import subprocess
    if os.name == "nt":
        cmd = ["ping", "-n", "1", "-w", str(timeout_ms), host]
        flags = 0x08000000                       # CREATE_NO_WINDOW
    else:
        cmd = ["ping", "-c", "1", "-W", str(max(1, timeout_ms // 1000)), host]
        flags = 0
    t0 = time.perf_counter()
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout_ms / 1000.0 + 2,
                           creationflags=flags)
        out = r.stdout.decode("cp850" if os.name == "nt" else "utf-8", "ignore")
    except Exception as exc:
        return False, None, _short(exc)
    if r.returncode == 0 and "ttl" in out.lower():
        m = re.search(r"[=<]\s*([\d.,]+)\s*ms", out)
        ms = float(m.group(1).replace(",", ".")) if m else (time.perf_counter() - t0) * 1000.0
        return True, ms, ""
    return False, None, "keine Antwort"


def probe(host, port):
    return probe_tcp(host, port) if port else probe_ping(host)


def apple_icon_badge(color, size, glyph, dot):
    """Seitenleisten-Symbol mit kleinem Statuspunkt unten rechts."""
    key = ("badge", color, size, glyph, dot)
    if key not in _APPLE_IMG:
        f = size / 20.0
        layers = [(0.5, 0.5, size - 0.5, size - 0.5, 4.6 * f, color)]
        for (x0, y0, x1, y1, r, c) in APPLE_GLYPHS.get(glyph, []):
            layers.append((x0 * f, y0 * f, x1 * f, y1 * f, r * f, "#FFFFFF" if c == "W" else color))
        if dot:
            d = size * 0.42
            layers.append((size - d - 0.5, size - d - 0.5, size - 0.5, size - 0.5, d / 2, "#000000"))
            e = d * 0.62
            o = (d - e) / 2
            layers.append((size - d - 0.5 + o, size - d - 0.5 + o, size - 0.5 - o, size - 0.5 - o,
                           e / 2, dot))
        _APPLE_IMG[key] = apple_shape(size, size, layers)
    return _APPLE_IMG[key]


STATE_COL = {"ok": APPLE["green"], "part": APPLE["orange"], "bad": APPLE["red"],
             "none": APPLE["gray"], "wait": APPLE["gray"]}


class OverviewPage(tk.Frame):
    """Startseite: jedes Geraet als Kachel mit Live-Erreichbarkeit."""
    TW, TH = 240, 104

    def __init__(self, parent, app):
        A = APPLE
        super().__init__(parent, bg=A["bg"])
        self.app = app
        F = A.get("font", "Segoe UI")
        self.F = F
        hdr = tk.Frame(self, bg=A["bg"])
        hdr.pack(fill="x")
        tk.Label(hdr, text="\u00dcbersicht", bg=A["bg"], fg="#FFFFFF",
                 font=(F, 22, "bold")).pack(side="left", padx=(14, 10), pady=(10, 2))
        self.sum = tk.Label(hdr, text="pr\u00fcfe Ger\u00e4te ...", bg=A["bg"], fg=A["label2"],
                            font=(F, 10))
        self.sum.pack(side="left", pady=(18, 2))
        ttk.Button(hdr, text="Jetzt pr\u00fcfen", style="Accent.TButton",
                   command=lambda: app.check_all(force=True)).pack(side="right", padx=14, pady=(14, 2))
        # Gesamtbalken: Anteil erreichbarer Geraete
        self.bar = tk.Canvas(self, height=6, bg=A["bg"], highlightthickness=0)
        self.bar.pack(fill="x", padx=14, pady=(6, 10))
        self.grid_fr = tk.Frame(self, bg=A["bg"])
        self.grid_fr.pack(fill="both", expand=True, padx=8)
        self.img = apple_shape(self.TW, self.TH, [(0.5, 0.5, self.TW - 0.5, self.TH - 0.5, 14, A["card"])])
        self.img_hi = apple_shape(self.TW, self.TH, [(0.5, 0.5, self.TW - 0.5, self.TH - 0.5, 14, A["fill"])])
        self.tiles = {}
        self.order = []
        self._cols = 0
        foot = tk.Label(self, text="Kachel anklicken \u00f6ffnet das Ger\u00e4t  \u00b7  F5 l\u00e4dt die "
                        "aktuelle Seite neu  \u00b7  Strg+0 \u00dcbersicht, Strg+1 ... 9 Seiten  \u00b7  "
                        "Ger\u00e4te ein/aus: Seite \u201eGer\u00e4te\u201c",
                        bg=A["bg"], fg=A["label2"], font=(F, 9))
        foot.pack(side="bottom", anchor="w", padx=14, pady=(6, 10))
        # v1.14.0: Hinweis, wenn kein Geraet aktiv ist
        self.empty = tk.Label(self, text="Kein Ger\u00e4t aktiv - auf der Seite \u201eGer\u00e4te\u201c "
                              "einschalten.", bg=A["bg"], fg=A["label2"], font=(F, 11))
        self.grid_fr.bind("<Configure>", lambda e: self._regrid())

    def _empty_hint(self):
        try:
            if self.order:
                self.empty.pack_forget()
            else:
                self.empty.pack(side="top", anchor="w", padx=14, pady=20, before=self.grid_fr)
        except Exception:
            pass

    def remove(self, mod):
        """v1.14.0: Kachel eines deaktivierten Geraets entfernen."""
        t = self.tiles.pop(mod, None)
        if mod in self.order:
            self.order.remove(mod)
        if t:
            try:
                t["cv"].destroy()
            except Exception:
                pass
        self._cols = 0
        self._regrid()
        self._summary()
        self._empty_hint()

    def add(self, mod, label, color, index=None):
        A = APPLE
        F = self.F
        cv = tk.Canvas(self.grid_fr, width=self.TW, height=self.TH, bg=A["bg"],
                       highlightthickness=0, cursor="hand2")
        bgid = cv.create_image(0, 0, image=self.img, anchor="nw")
        try:
            cv.create_image(16, 16, image=apple_icon(color, 30, glyph=label), anchor="nw")
        except Exception:
            pass
        cv.create_text(58, 20, text=label, fill="#FFFFFF", font=(F, 12, "bold"), anchor="w")
        sub = cv.create_text(58, 39, text="", fill=A["label2"], font=(F, 9), anchor="w")
        cv.create_text(self.TW - 16, 22, text="\u203a", fill=A["fill3"], font=(F, 18), anchor="e")
        dot = cv.create_oval(18, 65, 28, 75, fill=A["gray"], outline="")
        st = cv.create_text(36, 70, text="noch nicht gepr\u00fcft", fill=A["label2"],
                            font=(F, 10, "bold"), anchor="w")
        ms = cv.create_text(self.TW - 16, 70, text="", fill=A["label2"], font=(F, 9), anchor="e")
        note = cv.create_text(36, 89, text="", fill=A["label2"], font=(F, 9), anchor="w")
        cv.bind("<Enter>", lambda e: cv.itemconfigure(bgid, image=self.img_hi))
        cv.bind("<Leave>", lambda e: cv.itemconfigure(bgid, image=self.img))
        cv.bind("<Button-1>", lambda e: self.app.show(mod))
        self.tiles[mod] = dict(cv=cv, sub=sub, dot=dot, st=st, ms=ms, note=note, state="wait")
        if index is None or index >= len(self.order):
            self.order.append(mod)
        else:
            self.order.insert(max(0, index), mod)
        self._cols = 0
        self._regrid()
        self._empty_hint()

    def _regrid(self):
        try:
            w = max(1, self.grid_fr.winfo_width())
        except Exception:
            w = 760
        cols = max(1, min(4, w // (self.TW + 12)))
        if cols == self._cols:
            return
        self._cols = cols
        for i, mod in enumerate(self.order):
            self.tiles[mod]["cv"].grid(row=i // cols, column=i % cols, padx=6, pady=6, sticky="nw")

    def set_tile(self, mod, state, text, sub="", ms=""):
        t = self.tiles.get(mod)
        if not t:
            return
        cv = t["cv"]
        col = STATE_COL.get(state, APPLE["gray"])
        cv.itemconfigure(t["dot"], fill=col)
        cv.itemconfigure(t["st"], text=text, fill=col if state in ("ok", "part", "bad") else APPLE["label2"])
        if sub is not None:
            cv.itemconfigure(t["sub"], text=sub)
        if state == "bad":                  # Grund unter dem Status, keine Zeit
            n = ms or ""
            cv.itemconfigure(t["note"], text=(n[:30] + "...") if len(n) > 33 else n)
            cv.itemconfigure(t["ms"], text="")
        else:
            cv.itemconfigure(t["note"], text="")
            cv.itemconfigure(t["ms"], text=ms)
        t["state"] = state
        self._summary()

    def _summary(self):
        st = [t["state"] for t in self.tiles.values()]
        known = [s for s in st if s in ("ok", "part", "bad")]
        ok = sum(1 for s in st if s == "ok")
        if not st:
            self.sum.configure(text="kein Ger\u00e4t aktiv")
        elif not known:
            self.sum.configure(text="pr\u00fcfe Ger\u00e4te ...")
        else:
            self.sum.configure(text="%d von %d Ger\u00e4ten erreichbar  \u00b7  Stand %s"
                               % (ok, len(known), time.strftime("%H:%M:%S")))
        cv = self.bar
        cv.delete("all")
        w = max(1, cv.winfo_width())
        cv.create_rectangle(0, 0, w, 6, fill=APPLE["fill"], outline="")
        if known:
            x = 0.0
            for s, col in (("ok", APPLE["green"]), ("part", APPLE["orange"]), ("bad", APPLE["red"])):
                n = sum(1 for k in known if k == s)
                if n:
                    x2 = x + w * n / float(len(known))
                    cv.create_rectangle(x, 0, x2, 6, fill=col, outline="")
                    x = x2


class ToastBar(object):
    """Kurze Meldung unten im Fenster, faehrt ein und verschwindet selbst."""

    def __init__(self, root):
        A = APPLE
        F = A.get("font", "Segoe UI")
        self.root = root
        self.fr = tk.Frame(root, bg=A["fill"], bd=0, highlightthickness=1,
                           highlightbackground=A["fill3"])
        self.strip = tk.Frame(self.fr, bg=A["blue"], width=5)
        self.strip.pack(side="left", fill="y")
        self.lbl = tk.Label(self.fr, text="", bg=A["fill"], fg="#FFFFFF", font=(F, 10),
                            padx=14, pady=9, wraplength=560, justify="left")
        self.lbl.pack(side="left")
        self.job = None
        self.anim = None
        self.fr.bind("<Button-1>", lambda e: self.hide())
        self.lbl.bind("<Button-1>", lambda e: self.hide())

    def show(self, text, kind="info"):
        col = {"ok": APPLE["green"], "bad": APPLE["red"], "warn": APPLE["orange"]}.get(kind, APPLE["blue"])
        self.strip.configure(bg=col)
        self.lbl.configure(text=text)
        for j in (self.job, self.anim):
            if j is not None:
                try:
                    self.root.after_cancel(j)
                except Exception:
                    pass
        self.fr.lift()
        self._slide(36)
        self.job = self.root.after(3600 if kind != "bad" else 6000, self.hide)

    def _slide(self, off):
        self.fr.place(relx=0.5, rely=1.0, anchor="s", y=-18 + off)
        if off > 0:
            self.anim = self.root.after(16, lambda: self._slide(max(0, off - 6)))
        else:
            self.anim = None

    def hide(self):
        try:
            self.fr.place_forget()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# v1.12.0  UPDATES OHNE NEUE EXE (Prinzip wie Pfeiffer-Audio Rechnung)
#  Die EXE enthaelt einen festen Starter (StudioControlApp_Start.py). Er startet
#  entweder das in der EXE eingebaute Programm oder eine neuere Version, die per
#  Update-Datei (.scupdate) eingespielt wurde und unter
#  Dokumente\Studio Control App\Programm\versionen\<version>\ liegt.
#  - .scupdate = ZIP mit update.json (Format, Version, Dateiliste + SHA-256)
#    und files/StudioControlApp.py
#  - Pruefung vor dem Einspielen: Format, Version neuer, Pruefsummen, Python-
#    Syntax, Versionsnummer im Programm, benoetigte Bibliotheken in der EXE
#  - Startet ein Update zweimal nicht bis zum Fenster oder stuerzt beim Start ab,
#    schaltet der Starter automatisch auf die vorherige Version zurueck.
#  - Aeltere installierte Versionen koennen wieder aktiviert werden.
# ---------------------------------------------------------------------------
import zipfile as _zipfile

UPDATE_FORMAT = "Studio-Control-Update"
UPDATE_EXT = ".scupdate"
UPDATE_MAIN = "StudioControlApp.py"
LAUNCHER_VER = os.environ.get("SC_LAUNCHER") or ""
CORE_SOURCE = os.environ.get("SC_CORE_SOURCE") or "direkt"
_START_MARKED = [False]
UPD_VER_RE = re.compile(r"\d+(\.\d+){1,3}")


def _documents_dir():
    if sys.platform.startswith("win"):
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(260)
            if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and os.path.isdir(buf.value):
                return buf.value
        except Exception:
            pass
    home = os.path.expanduser("~")
    for name in ("Documents", "Dokumente"):
        p = os.path.join(home, name)
        if os.path.isdir(p):
            return p
    return home


def sc_app_dir():
    return os.environ.get("SC_APPDIR") or os.path.join(_documents_dir(), "Studio Control App", "Programm")


def vtuple(v):
    t = [int(n) for n in re.findall(r"\d+", str(v or "0"))[:4]]
    return tuple(t + [0] * (4 - len(t)))


def _rj(p, default=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _wj(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def mark_start_ok():
    """Fenster ist da -> der Starter gilt diese Version als lauffaehig."""
    if _START_MARKED[0] or not LAUNCHER_VER:
        return
    _START_MARKED[0] = True
    sp = os.path.join(sc_app_dir(), "start.json")
    st = _rj(sp, {}) or {}
    st.update({"ok": True, "tries": 0, "ok_zeit": time.strftime("%Y-%m-%d %H:%M:%S")})
    try:
        _wj(sp, st)
    except Exception:
        pass


def _has_module(name):
    try:
        import importlib.util as _iu
        return _iu.find_spec(name) is not None
    except Exception:
        return False


def installed_updates():
    vd = os.path.join(sc_app_dir(), "versionen")
    out = []
    if os.path.isdir(vd):
        for v in os.listdir(vd):
            m = _rj(os.path.join(vd, v, "update.json"))
            if m and not v.endswith((".neu", ".alt")):
                out.append({"version": v, "datum": m.get("date", ""), "changelog": m.get("changelog", "")})
    return sorted(out, key=lambda r: vtuple(r["version"]), reverse=True)


def update_info():
    act = _rj(os.path.join(sc_app_dir(), "aktiv.json"), {}) or {}
    return {"version": VERSION, "source": CORE_SOURCE, "launcher": LAUNCHER_VER,
            "builtin": os.environ.get("SC_BUILTIN_VER") or (VERSION if CORE_SOURCE != "update" else ""),
            "active": act.get("version") or "builtin", "defekt": act.get("defekt") or [],
            "installed": installed_updates(), "hinweis": _rj(os.path.join(sc_app_dir(), "hinweis.json")),
            "app_dir": sc_app_dir()}


def restart_cmd():
    """Startbefehl fuer eine neue Instanz (ueber den Starter)."""
    if getattr(sys, "frozen", False):
        cmd = [sys.executable]
    else:
        lp = os.environ.get("SC_LAUNCHER_PATH")
        cmd = [sys.executable, lp] if lp else [sys.executable, os.path.abspath(sys.argv[0])]
    return cmd + ["--wait-pid", str(os.getpid())]


def spawn_restart():
    import subprocess
    env = dict(os.environ)
    for k in list(env):
        if k.startswith("_MEI") or k.startswith("_PYI") or k in ("SC_CORE_SOURCE", "SC_BUILTIN_VER", "SC_LAUNCHER", "SC_RES"):
            env.pop(k, None)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    kw = {"env": env, "close_fds": True}
    if sys.platform.startswith("win"):
        kw["creationflags"] = 0x00000008 | 0x00000200   # DETACHED_PROCESS | NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    subprocess.Popen(restart_cmd(), **kw)


def read_update_manifest(path):
    try:
        z = _zipfile.ZipFile(path)
    except (_zipfile.BadZipFile, OSError):
        raise ValueError("Das ist keine g\u00fcltige Update-Datei (%s)." % UPDATE_EXT)
    try:
        man = json.loads(z.read("update.json").decode("utf-8"))
    except Exception:
        z.close()
        raise ValueError("Keine Update-Datei f\u00fcr die Studio Control App (update.json fehlt).")
    if not isinstance(man, dict) or man.get("format") != UPDATE_FORMAT:
        z.close()
        raise ValueError("Keine Update-Datei f\u00fcr die Studio Control App.")
    return z, man


def install_scupdate(path, allow_same=False):
    z, man = read_update_manifest(path)
    with z:
        ver = str(man.get("version") or "")
        main_ = man.get("main") or UPDATE_MAIN
        if not UPD_VER_RE.fullmatch(ver):
            raise ValueError("Update-Datei ohne g\u00fcltige Versionsnummer.")
        if not isinstance(main_, str) or not re.fullmatch(r"[\w\-. ]+\.py", main_):
            raise ValueError("Update-Datei mit ung\u00fcltiger Programmdatei.")
        if vtuple(ver) < vtuple(VERSION) or (vtuple(ver) == vtuple(VERSION) and not allow_same):
            raise ValueError("v%s ist nicht neuer als die laufende Version v%s. \u00c4ltere Versionen kannst du "
                             "unter 'Installierte Versionen' wieder aktivieren." % (ver, VERSION))
        if not LAUNCHER_VER:
            raise ValueError("Das Programm l\u00e4uft ohne Starter (direkt als .py oder alte EXE). Bitte einmalig die "
                             "EXE ab v1.12.0 bauen (build_StudioControlApp_v1.12.0.bat) - danach kommen alle "
                             "Updates nur noch als %s-Datei." % UPDATE_EXT)
        if vtuple(man.get("min_launcher") or "0") > vtuple(LAUNCHER_VER):
            raise ValueError("Dieses Update braucht eine neuere EXE (Starter ab v%s, vorhanden v%s). Bitte einmalig "
                             "die neue EXE bauen." % (man.get("min_launcher"), LAUNCHER_VER))
        missing = [m for m in (man.get("requires") or []) if not _has_module(m)]
        if missing:
            raise ValueError("Dieses Update braucht Bibliotheken, die in deiner EXE fehlen (%s). Bitte einmalig die "
                             "neue EXE bauen." % ", ".join(missing))
        names = set(z.namelist())
        files = man.get("files") or []
        if not isinstance(files, list) or not all(isinstance(f, dict) and isinstance(f.get("path"), str)
                                                  and f["path"].strip() for f in files):
            raise ValueError("Update-Datei unvollst\u00e4ndig oder besch\u00e4digt (Dateiliste).")
        if not any(f.get("path") == main_ for f in files):
            raise ValueError("Update-Datei unvollst\u00e4ndig (Programmdatei fehlt).")
        for f in files:
            pth = f["path"]
            if pth.startswith(("/", "\\")) or ".." in re.split(r"[\\/]", pth) or ":" in pth:
                raise ValueError("Update-Datei enth\u00e4lt ung\u00fcltige Pfade.")
            if "files/" + pth not in names:
                raise ValueError("Update-Datei unvollst\u00e4ndig (%s fehlt)." % pth)
            if hashlib.sha256(z.read("files/" + pth)).hexdigest() != f.get("sha256"):
                raise ValueError("Update-Datei ist besch\u00e4digt (%s) - bitte neu herunterladen." % pth)
        try:
            src_ = z.read("files/" + main_).decode("utf-8")
            compile(src_, main_, "exec")
        except (SyntaxError, UnicodeDecodeError) as e:
            raise ValueError("Update-Datei fehlerhaft (%s) - nicht installiert." % e)
        mv_ = re.search(r'^VERSION\s*=\s*"([^"]+)"', src_, re.M)
        if not mv_ or vtuple(mv_.group(1)) != vtuple(ver):
            raise ValueError("Update-Datei widerspr\u00fcchlich: Programm meldet v%s, Paket v%s."
                             % (mv_.group(1) if mv_ else "?", ver))
        base = os.path.join(sc_app_dir(), "versionen")
        vd, tmpd = os.path.join(base, ver), os.path.join(base, ver + ".neu")
        import shutil
        shutil.rmtree(tmpd, ignore_errors=True)
        try:
            for f in files:
                dst = os.path.join(tmpd, *re.split(r"[\\/]", f["path"]))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(dst, "wb") as fh:
                    fh.write(z.read("files/" + f["path"]))
            _wj(os.path.join(tmpd, "update.json"), man)
            if os.path.isdir(vd):
                shutil.rmtree(vd + ".alt", ignore_errors=True)
                os.replace(vd, vd + ".alt")
                shutil.rmtree(vd + ".alt", ignore_errors=True)
            os.replace(tmpd, vd)
        except OSError as e:
            shutil.rmtree(tmpd, ignore_errors=True)
            raise ValueError("Update konnte nicht abgelegt werden: %s" % e)
    ap = os.path.join(sc_app_dir(), "aktiv.json")
    act = _rj(ap, {}) or {}
    prev = VERSION if CORE_SOURCE == "update" else "builtin"
    _wj(ap, {"version": ver, "main": main_, "vorher": prev, "installiert": time.strftime("%Y-%m-%d %H:%M"),
             "defekt": [v for v in (act.get("defekt") or []) if v != ver]})
    try:
        os.remove(os.path.join(sc_app_dir(), "start.json"))
    except Exception:
        pass
    prune_versions(ver, prev)
    return {"ok": True, "version": ver, "changelog": man.get("changelog", ""), "vorher": prev}


def prune_versions(ver, prev):
    """aktive, vorherige und die drei neuesten Versionen behalten"""
    import shutil
    keep = {ver, prev} | {r["version"] for r in installed_updates()[:3]}
    for r in installed_updates():
        if r["version"] not in keep:
            shutil.rmtree(os.path.join(sc_app_dir(), "versionen", r["version"]), ignore_errors=True)


def activate_version(ver):
    ap = os.path.join(sc_app_dir(), "aktiv.json")
    act = _rj(ap, {}) or {}
    if ver != "builtin" and not UPD_VER_RE.fullmatch(str(ver)):
        raise ValueError("Ung\u00fcltige Version.")
    if ver != "builtin":
        man = _rj(os.path.join(sc_app_dir(), "versionen", ver, "update.json"))
        if not man:
            raise ValueError("Version %s ist nicht installiert." % ver)
        act["main"] = man.get("main") or UPDATE_MAIN
    builtin = os.environ.get("SC_BUILTIN_VER") or "0"
    act.update({"vorher": VERSION if CORE_SOURCE == "update" else "builtin", "version": ver,
                "fest": ver != "builtin" and vtuple(ver) < vtuple(builtin), "fest_builtin": builtin,
                "defekt": [v for v in (act.get("defekt") or []) if v != ver]})
    _wj(ap, act)
    try:
        os.remove(os.path.join(sc_app_dir(), "start.json"))
    except Exception:
        pass
    return {"ok": True, "version": ver}


def find_update_files():
    """Neueste .scupdate in Downloads/Desktop/Programmordner, die neuer ist als die laufende Version."""
    home = os.path.expanduser("~")
    dirs = [os.path.join(home, "Downloads"), os.path.join(home, "Desktop"),
            os.path.join(_documents_dir(), "Studio Control App"), _base_dir()]
    best = None
    for d in dirs:
        try:
            names = os.listdir(d)
        except Exception:
            continue
        for fn in names:
            if not fn.lower().endswith(UPDATE_EXT):
                continue
            p = os.path.join(d, fn)
            try:
                z, man = read_update_manifest(p)
                z.close()
            except Exception:
                continue
            v = str(man.get("version") or "")
            if vtuple(v) > vtuple(VERSION) and (best is None or vtuple(v) > vtuple(best[1])):
                best = (p, v, man.get("changelog", ""))
    return best


# ---------------------------------------------------------------------------
# v1.16.0  HANDBUCH UND LIZENZVERTRAG IM PROGRAMM
#  Gesucht wird neben der laufenden Programmversion (eingespielte Version,
#  Setup-Ordner, EXE-Inhalt), dann im Programmordner. Zum Oeffnen wird die
#  Datei in den Datenordner kopiert (die EXE entpackt nur in einen Temp-Ordner).
# ---------------------------------------------------------------------------
def find_doc(name):
    dirs = []
    for d in (os.environ.get("SC_RES"), os.path.dirname(os.path.abspath(__file__)), _base_dir(),
              getattr(sys, "_MEIPASS", None), os.path.dirname(sys.executable)):
        if d and d not in dirs:
            dirs.append(d)
    for d in dirs:
        p = os.path.join(d, name)
        if os.path.isfile(p):
            return p
    return None


def open_doc(name, what):
    src = find_doc(name)
    if not src:
        try:
            messagebox.showinfo(what, "%s ist in dieser Programmversion nicht enthalten (%s)." % (what, name))
        except Exception:
            pass
        return False
    dst = src
    try:
        dd = os.path.join(sc_app_dir(), "Dokumente")
        os.makedirs(dd, exist_ok=True)
        dst = os.path.join(dd, name)
        with open(src, "rb") as fi:
            data = fi.read()
        try:
            same = os.path.getsize(dst) == len(data)
        except Exception:
            same = False
        if not same:
            with open(dst, "wb") as fo:
                fo.write(data)
    except Exception:
        dst = src
    try:
        if sys.platform.startswith("win"):
            os.startfile(dst)
        else:
            webbrowser.open("file://" + dst)
        return True
    except Exception as exc:
        try:
            messagebox.showerror(what, "Konnte %s nicht öffnen:\n%s" % (dst, exc))
        except Exception:
            pass
        return False


def open_handbook(_e=None):
    return open_doc(HANDBOOK_FILE, "Handbuch")


def open_eula(_e=None):
    return open_doc(EULA_FILE, "Lizenzvertrag")


# ---------------------------------------------------------------------------
# v1.18.0: Lizenzschluessel (Pfeiffer-Lizenzsystem, Format v1)
#   Schluessel : Name|Ablauf|Produkt|Bindung|Signatur
#     Name     : Name oder E-Mail-Adresse des Lizenznehmers (E-Mail klein verglichen)
#     Ablauf   : JJJJ-MM-TT, 9999-12-31 = unbegrenzt
#     Produkt  : PY-STUDIOCONTROL
#     Bindung  : "*" = keine, sonst MAC-Adresse dieses Rechners (aa:bb:cc:dd:ee:ff)
#     Signatur : HMAC-SHA256(Produkt-Key, "Name|Ablauf|Produkt|Bindung") als Hex
#   Ohne gueltigen Schluessel: Fenster "Lizenzschluessel" statt Programm, Handy-App gesperrt.
#   Nachpruefung jede Stunde (Ablauf ueber Mitternacht). Schluessel liegt in
#   Dokumente\Studio Control App\schluessel.txt und bleibt bei Updates erhalten.
#   Produkt-Key: im Pfeiffer Lizenz Keygen (ab 1.4.0) Reiter "Programm lizenzieren"
#   die .scupdate bzw. den Programmordner waehlen -> traegt die vier Teile hier ein.
#   Solange nur Nullen stehen, ist die Pruefung NICHT scharf (Programm laeuft frei).
#   Form der beiden Listen nicht aendern. Nur hashlib (eigenes HMAC).
# ---------------------------------------------------------------------------
LIC_PRODUKT = "PY-STUDIOCONTROL"
LIC_KEY_PARTS = [
    "0000000000000000",   # Teil C
    "0000000000000000",   # Teil A
    "0000000000000000",   # Teil D
    "0000000000000000",   # Teil B
]
LIC_KEY_ORDER = [2, 4, 1, 3]  # Plaetze von A, B, C, D (ab 1)
LIC_UNLIMITED = "9999-12-31"
LIC_WARN_DAYS = 30
_LIC = {"ok": None, "text": "", "info": {}, "zeit": 0.0, "tag": "", "macs": None}


def lic_product_key():
    return "".join(LIC_KEY_PARTS[i - 1] for i in LIC_KEY_ORDER)


def lic_armed():
    return bool(lic_product_key().strip("0"))


def _lic_hmac(key, msg):
    if len(key) > 64:
        key = hashlib.sha256(key).digest()
    key = key + b"\x00" * (64 - len(key))
    inner = hashlib.sha256(bytes(b ^ 0x36 for b in key) + msg).digest()
    return hashlib.sha256(bytes(b ^ 0x5C for b in key) + inner).hexdigest()


def lic_macs():
    if _LIC["macs"] is not None:
        return _LIC["macs"]
    macs = []
    if sys.platform.startswith("win"):
        try:
            import subprocess
            out = subprocess.run(["getmac", "/fo", "csv", "/nh"], capture_output=True, text=True, timeout=8,
                                 creationflags=0x08000000).stdout
            for m in re.findall(r"(?:[0-9A-Fa-f]{2}-){5}[0-9A-Fa-f]{2}", out or ""):
                m = m.lower().replace("-", ":")
                if m not in macs:
                    macs.append(m)
        except Exception:
            pass
    _LIC["macs"] = macs
    return macs


def lic_file():
    return os.path.join(_documents_dir(), "Studio Control App", "schluessel.txt")


def lic_load():
    try:
        with open(lic_file(), encoding="utf-8-sig") as f:
            return f.read().strip()
    except Exception:
        return ""


def lic_save(text):
    p = lic_file()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")


def _lic_de(iso):
    try:
        return dt.date.fromisoformat(iso).strftime("%d.%m.%Y")
    except Exception:
        return iso


def lic_check(text):
    """-> (ok, meldung, info) - aendert nichts"""
    s = " ".join((text or "").strip().lstrip("﻿").split())
    s = s.replace(" |", "|").replace("| ", "|")
    if not s:
        return False, "Kein Lizenzschlüssel eingetragen", {}
    parts = [x.strip() for x in s.split("|")]
    if len(parts) != 5:
        return False, "Lizenzschlüssel hat das falsche Format", {}
    name, ablauf, pid, bindung, sig = parts
    if "@" in name:
        name = name.lower()
    info = {"name": name, "ablauf": ablauf, "produkt": pid, "bindung": bindung}
    if pid != LIC_PRODUKT:
        return False, "Der Schlüssel gehört zu einem anderen Produkt (%s)" % pid, info
    if _lic_hmac(lic_product_key().encode("utf-8"), "|".join([name, ablauf, pid, bindung]).encode("utf-8")) != sig.lower():
        return False, "Lizenzschlüssel ist ungültig (Signatur stimmt nicht)", info
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", ablauf):
            raise ValueError
        rest = (dt.date.fromisoformat(ablauf) - dt.date.today()).days
    except ValueError:
        return False, "Ablaufdatum im Schlüssel ist ungültig", info
    info["tage"] = rest
    if rest < 0:
        return False, "Die Lizenz ist am %s abgelaufen" % _lic_de(ablauf), info
    if bindung != "*" and bindung.lower().replace("-", ":") not in lic_macs():
        return False, "Die Lizenz ist an einen anderen Rechner gebunden (%s)" % bindung, info
    if ablauf == LIC_UNLIMITED:
        return True, "Lizenz: %s (unbegrenzt)" % name, info
    if rest <= LIC_WARN_DAYS:
        return True, "Lizenz: %s - läuft in %d Tagen ab (%s)" % (name, rest, _lic_de(ablauf)), info
    return True, "Lizenz: %s bis %s" % (name, _lic_de(ablauf)), info


def lic_ok(force=False):
    """darf das Programm laufen? Prueft spaetestens jede Stunde und bei Tageswechsel neu."""
    if not lic_armed():
        _LIC.update(ok=True, text="Lizenzprüfung noch nicht aktiviert (Produkt-Key fehlt)")
        return True
    heute = dt.date.today().isoformat()
    if force or _LIC["ok"] is None or _LIC["tag"] != heute or time.time() - _LIC["zeit"] > 3600:
        ok, txt, info = lic_check(lic_load())
        if ok != _LIC["ok"]:
            print("[LIZENZ] %s | %s" % ("OK" if ok else "GESPERRT", txt))
        _LIC.update(ok=ok, text=txt, info=info, zeit=time.time(), tag=heute)
    return bool(_LIC["ok"])


def lic_dialog(parent, title_text=""):
    """Fenster zum Eintragen des Schluessels. -> True, wenn danach ein gueltiger Schluessel gespeichert ist"""
    A = APPLE
    F = A.get("font", "Segoe UI")
    win = tk.Toplevel(parent)
    win.title("%s - Lizenzschlüssel" % APP_NAME)
    win.configure(bg="#1C1C1E")
    win.resizable(False, False)
    res = {"ok": False}
    tk.Label(win, text="Pfeiffer Audio", bg="#1C1C1E", fg=A.get("label2", "#8E8E93"), font=(F, 10)).pack(
        anchor="w", padx=22, pady=(18, 0))
    tk.Label(win, text=APP_NAME, bg="#1C1C1E", fg="#FFFFFF", font=(F, 20, "bold")).pack(anchor="w", padx=22)
    tk.Label(win, text="Version %s · Produkt %s · %s" % (VERSION, LIC_PRODUKT, COPYRIGHT), bg="#1C1C1E",
             fg=A.get("label2", "#8E8E93"), font=(F, 9)).pack(anchor="w", padx=22)
    tk.Label(win, text=title_text or "Nutzung nur mit einem Lizenzschlüssel von T. Pfeiffer.", bg="#1C1C1E",
             fg="#FF9F0A", font=(F, 10), wraplength=560, justify="left").pack(anchor="w", padx=22, pady=(10, 8))
    tk.Label(win, text="Lizenzschlüssel (so einfügen, wie er geliefert wurde):", bg="#1C1C1E", fg="#FFFFFF",
             font=(F, 10)).pack(anchor="w", padx=22)
    tx = tk.Text(win, width=70, height=4, wrap="char", bg="#2C2C2E", fg="#FFFFFF", insertbackground="#FFFFFF",
                 relief="flat", font=("Consolas", 10))
    tx.pack(padx=22, pady=(4, 6))
    tx.insert("1.0", lic_load())
    st = tk.Label(win, text="", bg="#1C1C1E", fg="#FF453A", font=(F, 10), wraplength=560, justify="left")
    st.pack(anchor="w", padx=22)
    if lic_load():
        st.configure(text="● " + lic_check(lic_load())[1])
    macs = lic_macs()
    tk.Label(win, text="Rechner-Kennung (MAC) für eine gebundene Lizenz: %s" % (", ".join(macs) or "nicht ermittelbar"),
             bg="#1C1C1E", fg=A.get("label2", "#8E8E93"), font=(F, 9), wraplength=560, justify="left").pack(
        anchor="w", padx=22, pady=(8, 0))
    bf = tk.Frame(win, bg="#1C1C1E")
    bf.pack(fill="x", padx=22, pady=(12, 18))

    def save():
        ok, txt, _i = lic_check(tx.get("1.0", "end"))
        if not ok:
            st.configure(text="● " + txt, fg="#FF453A")
            return
        try:
            lic_save(" ".join(tx.get("1.0", "end").split()))
        except Exception as exc:
            st.configure(text="● Speichern nicht möglich: %s" % exc, fg="#FF453A")
            return
        lic_ok(force=True)
        st.configure(text="● " + txt, fg="#30D158")
        res["ok"] = True
        win.after(700, win.destroy)

    def copy_mac():
        if macs:
            win.clipboard_clear()
            win.clipboard_append(macs[0])
            st.configure(text="Kennung %s kopiert." % macs[0], fg="#8E8E93")

    def eula():
        try:
            open_eula()
        except Exception:
            pass

    tk.Button(bf, text="Prüfen und speichern", command=save, bg="#0A84FF", fg="white", activebackground="#409CFF",
              relief="flat", font=(F, 10, "bold"), padx=14, pady=6, cursor="hand2").pack(side="right")
    tk.Button(bf, text="Abbrechen", command=win.destroy, bg="#3A3A3C", fg="white", relief="flat", font=(F, 10),
              padx=12, pady=6, cursor="hand2").pack(side="right", padx=6)
    tk.Button(bf, text="Kennung kopieren", command=copy_mac, bg="#3A3A3C", fg="white", relief="flat", font=(F, 10),
              padx=12, pady=6, cursor="hand2").pack(side="left")
    tk.Button(bf, text="Lizenzvertrag", command=eula, bg="#3A3A3C", fg="white", relief="flat", font=(F, 10),
              padx=12, pady=6, cursor="hand2").pack(side="left", padx=6)
    win.bind("<Return>", lambda e: save())
    win.update_idletasks()
    try:
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        win.geometry("+%d+%d" % (max(0, (sw - win.winfo_width()) // 2), max(0, (sh - win.winfo_height()) // 3)))
    except Exception:
        pass
    win.lift()
    win.focus_force()
    tx.focus_set()
    try:
        win.grab_set()
    except Exception:
        pass
    parent.wait_window(win)
    return res["ok"]


def lic_gate_start():
    """vor dem Hauptfenster: ohne gueltigen Schluessel nur das Schluesselfenster. -> darf starten?"""
    if lic_ok():
        return True
    mark_start_ok()     # the core runs - a missing key is no broken update (no rollback by the starter)
    root = tk.Tk()
    root.withdraw()
    try:
        try:
            apply_touch_theme(root)
        except Exception:
            pass
        ok = lic_dialog(root, _LIC["text"] + ". Ohne gültigen Schlüssel startet das Programm nicht.")
    finally:
        try:
            root.destroy()
        except Exception:
            pass
    return ok and lic_ok(force=True)


def lic_tick(app):
    """stuendliche Nachpruefung im laufenden Programm"""
    try:
        if not lic_ok():
            app.withdraw()
            if not lic_dialog(app, _LIC["text"] + ". Das Programm ist gesperrt."):
                app._on_close()
                return
            app.deiconify()
        elif lic_armed() and _LIC["info"].get("ablauf") != LIC_UNLIMITED and \
                _LIC["info"].get("tage", 9999) <= LIC_WARN_DAYS and not _LIC.get("warned"):
            _LIC["warned"] = True
            studio_toast(_LIC["text"] + " - bitte rechtzeitig verlängern lassen.", "warn")
    except Exception as exc:
        print("[LIZENZ] Nachpruefung: %s" % exc)
    try:
        app.after(3600 * 1000, lambda: lic_tick(app))
    except Exception:
        pass


LIC_LOCKED_HTML = ("<!doctype html><meta name=viewport content='width=device-width'><body style='background:#000;"
                   "color:#fff;font:17px -apple-system,sans-serif;padding:40px 24px'><h2>Studio Control</h2>"
                   "<p style='color:#FF9F0A'>Am PC ist kein gültiger Lizenzschlüssel eingetragen.</p>"
                   "<p style='color:#8E8E93'>Erst am PC unter Info &amp; Update &gt; Lizenzschlüssel eintragen.</p>")


class UpdatePage(tk.Frame):
    """Seite 'Info & Update': Version, Update-Datei einspielen, installierte Versionen."""

    def __init__(self, parent, app):
        A = APPLE
        super().__init__(parent, bg=A["bg"])
        self.app = app
        self.found = None
        F = A.get("font", "Segoe UI")
        hdr = tk.Frame(self, bg=A["bg"])
        hdr.pack(fill="x")
        tk.Label(hdr, text="Info & Update", bg=A["bg"], fg="#FFFFFF", font=(F, 22, "bold")).pack(
            side="left", padx=(14, 10), pady=(10, 4))
        tk.Label(hdr, text="Programm aktualisieren ohne neue EXE", bg=A["bg"], fg=A["label2"],
                 font=(F, 10)).pack(side="left", pady=(18, 4))
        self.body = ttk.Frame(self)
        self.body.pack(fill="both", expand=True, padx=8, pady=4)
        self.refresh()

    def _clear(self):
        for w in self.body.winfo_children():
            w.destroy()

    def refresh(self):
        self._clear()
        info = update_info()
        b = self.body
        pad = dict(padx=8, pady=3)
        # ---- Version
        lf = ttk.LabelFrame(b, text="Version")
        lf.pack(fill="x", padx=6, pady=6)
        src = {"builtin": "in der EXE eingebaut", "update": "per Update eingespielt",
               "direkt": "direkt als Python-Datei (ohne Starter)"}.get(info["source"], info["source"])
        rows = [("Programm", "v%s" % VERSION), ("L\u00e4uft als", src),
                ("Starter", ("v" + info["launcher"]) if info["launcher"] else "keiner - Updates erst nach einmaligem EXE-Bau"),
                ("Eingebaute Version", ("v" + info["builtin"]) if info["builtin"] else "-"),
                ("Update-Ordner", info["app_dir"])]
        for i, (k, v) in enumerate(rows):
            ttk.Label(lf, text=k, foreground=APPLE["label2"]).grid(row=i, column=0, sticky="w", **pad)
            ttk.Label(lf, text=v, wraplength=520, justify="left").grid(row=i, column=1, sticky="w", **pad)
        # ---- v1.16.0: Handbuch, Lizenz, Copyright
        df = ttk.LabelFrame(b, text="Handbuch und Lizenz")
        df.pack(fill="x", padx=6, pady=6)
        ttk.Button(df, text="Handbuch \u00f6ffnen (F1)", style="Accent.TButton",
                   command=open_handbook).grid(row=0, column=0, sticky="w", padx=8, pady=(6, 4))
        ttk.Button(df, text="Lizenzvertrag \u00f6ffnen", command=open_eula).grid(
            row=0, column=1, sticky="w", padx=4, pady=(6, 4))
        ttk.Label(df, text=COPYRIGHT, font=(APPLE.get("font", "Segoe UI"), 10, "bold")).grid(
            row=1, column=0, columnspan=3, sticky="w", **pad)
        ttk.Label(df, text=LICENSE_NOTE + " Es gilt der Lizenzvertrag (EULA) T. Pfeiffer, Fassung %s." % EULA_VER,
                  foreground=APPLE["orange"], wraplength=600, justify="left").grid(
            row=2, column=0, columnspan=3, sticky="w", padx=8, pady=(0, 8))
        # ---- v1.18.0: Lizenzschluessel
        lic_ok()
        kf = ttk.LabelFrame(b, text="Lizenzschl\u00fcssel")
        kf.pack(fill="x", padx=6, pady=6)
        col = APPLE["green"] if (_LIC["ok"] and lic_armed()) else APPLE["orange"]
        if lic_armed() and not _LIC["ok"]:
            col = APPLE["red"]
        ttk.Label(kf, text="\u25cf  " + _LIC["text"], foreground=col, wraplength=600, justify="left").grid(
            row=0, column=0, columnspan=3, sticky="w", **pad)
        ttk.Label(kf, text="Produkt", foreground=APPLE["label2"]).grid(row=1, column=0, sticky="w", **pad)
        ttk.Label(kf, text=LIC_PRODUKT).grid(row=1, column=1, sticky="w", **pad)
        ttk.Label(kf, text="Rechner-Kennung (MAC)", foreground=APPLE["label2"]).grid(row=2, column=0, sticky="w", **pad)
        ttk.Label(kf, text=", ".join(lic_macs()) or "nicht ermittelbar", wraplength=480, justify="left").grid(
            row=2, column=1, sticky="w", **pad)
        ttk.Label(kf, text="Gespeichert in", foreground=APPLE["label2"]).grid(row=3, column=0, sticky="w", **pad)
        ttk.Label(kf, text=lic_file(), wraplength=480, justify="left").grid(row=3, column=1, sticky="w", **pad)

        def _lic_change():
            if lic_dialog(self.winfo_toplevel(), "Neuen Lizenzschl\u00fcssel eintragen (z.B. nach einer Verl\u00e4ngerung)."):
                studio_toast(_LIC["text"], "ok")
            self.refresh()
        ttk.Button(kf, text="Schl\u00fcssel eintragen / wechseln", command=_lic_change).grid(
            row=4, column=0, sticky="w", padx=8, pady=(4, 8))
        hin = info.get("hinweis")
        if hin and hin.get("text"):
            hf = ttk.LabelFrame(b, text="Hinweis")
            hf.pack(fill="x", padx=6, pady=6)
            ttk.Label(hf, text="%s  (%s)" % (hin["text"], hin.get("datum", "")), foreground=APPLE["orange"],
                      wraplength=540, justify="left").pack(side="left", **pad)
            ttk.Button(hf, text="OK", command=self._clear_hint).pack(side="right", **pad)
        # ---- Einspielen
        uf = ttk.LabelFrame(b, text="Update einspielen")
        uf.pack(fill="x", padx=6, pady=6)
        ttk.Label(uf, text="Update-Datei (%s) ausw\u00e4hlen - das Programm pr\u00fcft sie, legt sie ab und startet neu. "
                  "Deine Einstellungen bleiben erhalten." % UPDATE_EXT, wraplength=600,
                  justify="left").grid(row=0, column=0, columnspan=3, sticky="w", **pad)
        ttk.Button(uf, text="Update-Datei ausw\u00e4hlen ...", style="Accent.TButton",
                   command=self.pick).grid(row=1, column=0, sticky="w", padx=8, pady=(4, 8))
        ttk.Button(uf, text="Nach Updates suchen", command=self.scan).grid(row=1, column=1, sticky="w", padx=4, pady=(4, 8))
        if self.found:
            p, v, cl = self.found
            ttk.Label(uf, text="Gefunden: v%s  (%s, Ordner %s)" % (v, os.path.basename(p), os.path.dirname(p)),
                      foreground=APPLE["green"], wraplength=600, justify="left").grid(
                row=2, column=0, columnspan=3, sticky="w", **pad)
            if cl:
                ttk.Label(uf, text="Neu: " + cl, foreground=APPLE["label2"], wraplength=600,
                          justify="left").grid(row=3, column=0, columnspan=3, sticky="w", **pad)
            ttk.Button(uf, text="v%s jetzt einspielen" % v, style="Accent.TButton",
                       command=lambda: self.install(p)).grid(row=4, column=0, sticky="w", padx=8, pady=(4, 10))
        # ---- Versionen
        vf = ttk.LabelFrame(b, text="Installierte Versionen")
        vf.pack(fill="x", padx=6, pady=6)
        lst = [{"version": "builtin", "datum": "", "changelog": "in der EXE eingebaut"}] + info["installed"]
        r = 0
        for it in lst:
            v = it["version"]
            name = ("Eingebaut (v%s)" % info["builtin"]) if v == "builtin" else "v" + v
            active = (v == info["active"]) or (v == "builtin" and info["active"] == "builtin")
            running = (v == "builtin" and info["source"] == "builtin") or (v == VERSION and info["source"] == "update")
            stat = "l\u00e4uft" if running else ("aktiv ab n\u00e4chstem Start" if active else "")
            if v in info["defekt"]:
                stat = "defekt (startete nicht)"
            ttk.Label(vf, text=name, font=(APPLE.get("font", "Segoe UI"), 10, "bold")).grid(row=r, column=0, sticky="w", **pad)
            ttk.Label(vf, text=it.get("datum", "")).grid(row=r, column=1, sticky="w", **pad)
            ttk.Label(vf, text=stat, foreground=APPLE["green"] if running else
                      (APPLE["red"] if "defekt" in stat else APPLE["label2"])).grid(row=r, column=2, sticky="w", **pad)
            if not active and info["launcher"]:
                ttk.Button(vf, text="Aktivieren", command=lambda vv=v: self.activate(vv)).grid(
                    row=r, column=3, sticky="e", **pad)
            r += 1
        if not info["launcher"]:
            ttk.Label(vf, text="Wechseln zwischen Versionen geht erst mit der EXE ab v1.12.0.",
                      foreground=APPLE["label2"]).grid(row=r, column=0, columnspan=4, sticky="w", **pad)
        bb = ttk.Frame(b)
        bb.pack(fill="x", padx=6, pady=(4, 12))
        ttk.Button(bb, text="Programm neu starten", command=self.app.restart).pack(side="left", padx=4)

    def _clear_hint(self):
        try:
            os.remove(os.path.join(sc_app_dir(), "hinweis.json"))
        except Exception:
            pass
        self.refresh()

    def scan(self, quiet=False):
        def done(res, err):
            self.found = res if err is None else None
            self.app.set_update_badge(bool(self.found))
            self.refresh()
            if self.found:
                studio_toast("Update v%s gefunden - Seite Info & Update" % self.found[1], "ok")
            elif not quiet:
                studio_toast("Kein neueres Update in Downloads, Desktop oder Programmordner gefunden.")
        run_bg(find_update_files, done)

    def pick(self):
        p = filedialog.askopenfilename(title="Update-Datei ausw\u00e4hlen",
                                       filetypes=[("Studio Control Update", "*" + UPDATE_EXT), ("Alle Dateien", "*.*")])
        if p:
            self.install(p)

    def install(self, path):
        try:
            res = install_scupdate(path)
        except ValueError as e:
            messagebox.showerror("Update", str(e))
            return
        except Exception as e:
            messagebox.showerror("Update", "Update fehlgeschlagen: %s" % _short(e))
            return
        self.found = None
        self.app.set_update_badge(False)
        self.refresh()
        txt = "v%s ist eingespielt.\n\n%s\n\nJetzt neu starten?" % (res["version"], res.get("changelog", "")[:600])
        if messagebox.askyesno("Update", txt):
            self.app.restart()
        else:
            studio_toast("v%s startet beim n\u00e4chsten Programmstart." % res["version"], "ok")

    def activate(self, ver):
        try:
            activate_version(ver)
        except ValueError as e:
            messagebox.showerror("Update", str(e))
            return
        self.refresh()
        name = "die eingebaute Version" if ver == "builtin" else "v" + ver
        if messagebox.askyesno("Update", "%s ist ab dem n\u00e4chsten Start aktiv.\n\nJetzt neu starten?" % name):
            self.app.restart()


def _base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(sys.argv[0] or __file__))


# ---------------------------------------------------------------------------
# Layout-Anpassung (v1.7.9): jeder Layer passt auf den Bildschirm
#  - ScrollPage: Layer in Canvas mit senkrechter/waagerechter Scrollleiste
#  - Werkzeugleisten (pack side=left) brechen automatisch in Zeilen um
#  - Tabellen werden auf die verfuegbare Breite skaliert
#  - lange Texte werden umgebrochen
# ---------------------------------------------------------------------------
LAYOUT_MAX_W = 760      # Ziel-Inhaltsbreite eines Layers (px)


def _frame_bg():
    try:
        return ttk.Style().lookup("TFrame", "background") or THEME.get("bg", "#000000")
    except Exception:
        return THEME.get("bg", "#000000")


class ScrollPage(tk.Frame):
    """Rahmen fuer einen Layer: Inhalt in self.inner, scrollt bei Bedarf."""

    def __init__(self, parent):
        bg = _frame_bg()
        super().__init__(parent, bg=bg, bd=0, highlightthickness=0)
        self.canvas = tk.Canvas(self, bg=bg,
                                bd=0, highlightthickness=0)
        self.vsb = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.hsb = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=self.vsb.set, xscrollcommand=self.hsb.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.inner = tk.Frame(self.canvas, bg=bg, bd=0,
                              highlightthickness=0)
        self._win = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self._vs_on = self._hs_on = False
        self.inner.bind("<Configure>", lambda e: self._sync())
        self.canvas.bind("<Configure>", lambda e: self._sync())
        # an das Hauptfenster binden (nicht bind_all): andere Layer, die
        # unbind_all("<MouseWheel>") aufrufen, entfernen diese Bindung nicht
        top = parent.winfo_toplevel()
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            top.bind(seq, self._wheel, add="+")

    def _sync(self):
        try:
            cw = max(1, self.canvas.winfo_width())
            ch = max(1, self.canvas.winfo_height())
            rw = self.inner.winfo_reqwidth()
            rh = self.inner.winfo_reqheight()
            w, h = max(cw, rw), max(ch, rh)
            self.canvas.itemconfigure(self._win, width=w, height=h)
            self.canvas.configure(scrollregion=(0, 0, w, h))
            self._show(self.vsb, rh > ch + 2, "_vs_on", dict(row=0, column=1, sticky="ns"))
            self._show(self.hsb, rw > cw + 2, "_hs_on", dict(row=1, column=0, sticky="ew"))
        except Exception:
            pass

    def _show(self, bar, on, attr, gi):
        if on and not getattr(self, attr):
            bar.grid(**gi)
            setattr(self, attr, True)
        elif not on and getattr(self, attr):
            bar.grid_remove()
            setattr(self, attr, False)

    def _wheel(self, event):
        # v1.8.0: zentrales Mausrad fuer den Layer. Liegt der Zeiger in einem
        # inneren Scrollbereich (Canvas mit Scrollleiste), scrollt dieser,
        # sonst der ganze Layer.
        try:
            if not self.winfo_ismapped():
                return
            w = event.widget
            if isinstance(w, str):
                return
            if not str(w).startswith(str(self)):
                return
            if w.winfo_class() in ("Text", "Treeview", "Listbox", "TCombobox"):
                return
            if getattr(event, "num", 0) == 4:
                step = -1
            elif getattr(event, "num", 0) == 5:
                step = 1
            else:
                step = -1 if event.delta > 0 else 1
            p = w
            while p is not None and p is not self:
                if (p is not self.canvas and p.winfo_class() == "Canvas"
                        and str(p.cget("yscrollcommand"))):
                    if tuple(p.yview()) != (0.0, 1.0):
                        p.yview_scroll(step * 3, "units")
                        return
                    break
                p = p.master
            if self._vs_on:
                self.canvas.yview_scroll(step * 3, "units")
        except Exception:
            pass


class _FlowBar(object):
    """Bricht nebeneinander gepackte Widgets eines Rahmens in Zeilen um."""

    def __init__(self, frame, items, max_w=None):
        self.max_w = max_w or LAYOUT_MAX_W
        self.frame = frame
        self.items = items            # [(widget, packinfo)]
        self.rows = []
        self.sig = None
        frame.bind("<Configure>", lambda e: self.reflow(e.width), add="+")
        self.reflow(self.max_w)

    def reflow(self, width):
        if width < 50:
            width = self.max_w
        rows, cur, used = [], [], 0
        for w, pi in self.items:
            if not w.winfo_exists():
                continue
            ww = w.winfo_reqwidth() + 2 * _pad_sum(pi.get("padx", 0))
            if cur and used + ww > width:
                rows.append(cur)
                cur, used = [], 0
            cur.append((w, pi))
            used += ww
        if cur:
            rows.append(cur)
        sig = tuple(len(r) for r in rows)
        if sig == self.sig:
            return
        self.sig = sig
        for w, _pi in self.items:
            try:
                w.pack_forget()
            except Exception:
                pass
        for r in self.rows:
            try:
                r.destroy()
            except Exception:
                pass
        self.rows = []
        bg = None
        try:
            if self.frame.winfo_class() in ("Frame", "Labelframe"):
                bg = self.frame.cget("background")
            else:
                st = str(self.frame.cget("style") or self.frame.winfo_class())
                bg = ttk.Style().lookup(st, "background") or None
        except Exception:
            bg = None
        for r in rows:
            rf = tk.Frame(self.frame, bd=0, highlightthickness=0, bg=bg or _frame_bg())
            rf.pack(side="top", fill="x", anchor="w")
            rf.lower()
            self.rows.append(rf)
            for w, pi in r:
                opts = dict(pi)
                for k in ("in", "side"):
                    opts.pop(k, None)
                try:
                    w.pack(in_=rf, side="left", **opts)
                    w.lift()
                except Exception:
                    pass


def _pad_sum(v):
    try:
        if isinstance(v, (tuple, list)):
            return sum(int(x) for x in v) // 2
        return int(v)
    except Exception:
        return 0


def _wrap_notebook_tabs(nb, max_w):
    """Ersetzt eine zu breite Reiterleiste durch umbrechende Tasten."""
    try:
        if nb.winfo_manager() != "pack":
            return False
        tabs = nb.tabs()
        if len(tabs) < 2:
            return False
        page_w = max(nb.nametowidget(t).winfo_reqwidth() for t in tabs)
        if nb.winfo_reqwidth() <= max_w or nb.winfo_reqwidth() <= page_w + 30:
            return False
        st = ttk.Style()
        try:
            st.layout("Flow.TNotebook.Tab", [])
            st.configure("Flow.TNotebook", tabmargins=0)
        except Exception:
            return False
        bar = ttk.Frame(nb.master)
        pi = nb.pack_info()
        bar.pack(before=nb, fill="x", padx=pi.get("padx", 0), pady=(4, 2))
        btns = []

        def sel(i):
            try:
                nb.select(i)
            except Exception:
                pass

        def mark(_e=None):
            try:
                cur = nb.index("current")
            except Exception:
                return
            for i, b in enumerate(btns):
                try:
                    b.configure(style="Accent.TButton" if i == cur else "TButton")
                except Exception:
                    pass
        for i, t in enumerate(tabs):
            txt = str(nb.tab(t, "text")).strip()
            b = ttk.Button(bar, text=txt, command=lambda i=i: sel(i))
            b.pack(side="left", padx=2, pady=2)
            btns.append(b)
        nb.configure(style="Flow.TNotebook")
        nb.bind("<<NotebookTabChanged>>", mark, add="+")
        mark()
        bar.update_idletasks()
        bar._flowbar = _FlowBar(bar, [(b, b.pack_info()) for b in btns], max_w)
        return True
    except Exception as exc:
        print("[LAYOUT] Reiter: %s" % exc)
        return False


def fit_layout(root, max_w=LAYOUT_MAX_W):
    """Passt einen fertig aufgebauten Layer an die Bildschirmbreite an."""
    try:
        root.update_idletasks()
    except Exception:
        pass
    stack = [root]
    while stack:
        w = stack.pop()
        try:
            kids = w.winfo_children()
        except Exception:
            continue
        cls = w.winfo_class()
        # 1) lange Beschriftungen umbrechen
        if cls in ("TLabel", "Label"):
            try:
                wl = int(float(str(w.cget("wraplength")) or 0))
                if not wl and w.cget("image") in ("", ()):
                    if w.winfo_reqwidth() > max_w * 0.6 or str(w.cget("textvariable")):
                        w.configure(wraplength=int(max_w * 0.9))
                elif wl > max_w * 0.9:
                    w.configure(wraplength=int(max_w * 0.9))
            except Exception:
                pass
        elif cls == "Text":
            try:
                rw = w.winfo_reqwidth()
                if rw > max_w:
                    ch = int(w.cget("width"))
                    w.configure(width=max(20, int(ch * float(max_w - 30) / rw)))
            except Exception:
                pass
        # 2) Tabellen auf die Breite skalieren
        elif cls == "Treeview":
            try:
                cols = list(w.cget("columns"))
                if str(w.cget("show")).find("tree") >= 0:
                    cols = ["#0"] + cols
                widths = [int(w.column(c, "width")) for c in cols]
                tot = sum(widths)
                lim = max_w - 40
                if tot > lim:
                    # feste, proportionale Spaltenbreiten auf genau die Zielbreite
                    # (ohne stretch, sonst waechst die Tabelle mit und schrumpft
                    # beim Verkleinern des Fensters nicht mehr)
                    f = float(lim) / tot
                    for c, cw in zip(cols, widths):
                        w.column(c, width=max(36, int(cw * f)), minwidth=30,
                                 stretch=False)
                    w.configure(height=w.cget("height"))   # Groesse neu berechnen
            except Exception:
                pass
        # 3) zu breite Reiterleisten -> umbrechende Tasten
        elif cls == "TNotebook":
            _wrap_notebook_tabs(w, max_w)
        # 4) breite Werkzeugleisten umbrechen
        elif cls in ("TFrame", "Frame", "TLabelframe", "Labelframe") and kids:
            try:
                if w.winfo_reqwidth() > max_w and not w.grid_slaves():
                    slaves = w.pack_slaves()
                    if len(slaves) > 1 and all(str(s.pack_info().get("side")) == "left"
                                                and str(s.pack_info().get("fill")) in ("none", "y")
                                                for s in slaves):
                        items = [(s, s.pack_info()) for s in slaves]
                        w._flowbar = _FlowBar(w, items, max_w)
                        continue
            except Exception:
                pass
        stack.extend(kids)



# ---------------------------------------------------------------------------
# v1.14.0  GERAETE AKTIVIEREN / DEAKTIVIEREN
#  Ein deaktiviertes Geraet wird gar nicht erst geladen: keine Seite, keine
#  Kachel, keine Verbindung, keine Abfrage, kein offener Port. Seine
#  Einstellungsdatei bleibt unangetastet und gilt beim Aktivieren wieder.
#  Aktivieren/Deaktivieren wirkt sofort (ohne Neustart).
# ---------------------------------------------------------------------------
DEV_CFG_NAME = "geraete_config.json"

# (Schluessel, Klasse, Name in der Seitenleiste, Seiten-Optionen, Wirkung beim Deaktivieren)
DEVICE_DEFS = [
    ("switch", SwitchModule, "Switch", {}, "SNMP-Abfrage des Switches endet"),
    ("fritzbox", FritzboxModule, "Fritz!Box", {}, "TR-064-Abfrage der Fritz!Box endet"),
    ("speedport", SpeedportModule, "Speedport", {}, "Abfrage des Speedports endet"),
    ("speedtest", SpeedtestModule, "Speedtest", {}, "laufende Messung und automatische Wiederholung enden"),
    ("clickshare", ClickShareModule, "ClickShare", {}, "REST-Abfrage der ClickShare endet"),
    ("stegos", StegosModule, "Mics", {"scroll": False},
     "Verbindung zur CP3-Bridge und Pegelmessung (Soundkarte) enden"),
    ("beamer", BeamerModule, "Beamer", {},
     "Steuerverbindung wird getrennt - frei f\u00fcr Q-SYS oder iPhone"),
    ("printer", PrinterModule, "Drucker", {"max_w": 560}, "Abfrage des Druckers endet"),
    ("touchpanel", TouchpanelModule, "Touchpanel", {},
     "CIP-Verbindung zur CP3 und Remote-API (Port 5050) enden"),
    ("tapo", TapoModule, "Steckdosen", {}, "Abfrage aller Tapo-Steckdosen endet"),
]
DEVICE_KEYS = [d[0] for d in DEVICE_DEFS]
DEVICE_BY_KEY = {d[0]: d for d in DEVICE_DEFS}


def dev_config_path():
    return os.path.join(_base_dir(), DEV_CFG_NAME)


def dev_load_config():
    """{schluessel: True/False}; unbekannte/fehlende Geraete gelten als aktiv."""
    cfg = _rj(dev_config_path(), {}) or {}
    akt = cfg.get("aktiv") if isinstance(cfg, dict) else None
    if not isinstance(akt, dict):
        akt = {}
    return {k: bool(akt.get(k, True)) for k in DEVICE_KEYS}


def dev_save_config(akt):
    try:
        _wj(dev_config_path(), {"aktiv": {k: bool(akt.get(k, True)) for k in DEVICE_KEYS},
                                "stand": time.strftime("%Y-%m-%d %H:%M:%S")})
    except Exception as exc:
        print("[GERAETE] Speichern fehlgeschlagen: %s" % exc)


# ---------------------------------------------------------------------------
# v1.19.0  PIN-SCHUTZ der Seite "Geraete" (6-stellig)
#   Die PIN wird beim Installieren im Setup festgelegt (Setup legt sie kurz in
#   geraete_pin_neu.txt ab, pin_setzen.py bzw. das Programm macht daraus sofort
#   geraete_pin.json und loescht die Klartext-Datei). Gespeichert wird nur ein
#   PBKDF2-SHA256-Hash mit Salz. Ohne PIN laesst sich kein Geraet an- oder
#   ausschalten (PC und Handy-App). Nach 5 Fehlversuchen 5 Minuten Sperre.
#   Nach richtiger PIN bleibt die Seite 2 Minuten entsperrt.
#   PIN vergessen: Setup erneut ausfuehren und eine neue PIN eingeben.
# ---------------------------------------------------------------------------
PIN_FILE = "geraete_pin.json"
PIN_NEW_FILE = "geraete_pin_neu.txt"
PIN_ITER = 200000
PIN_MAX_FAILS = 5
PIN_LOCK_S = 300
PIN_UNLOCK_S = 120
_PIN = {"fails": 0, "until": 0.0, "unlocked": 0.0}


def pin_path():
    return os.path.join(_base_dir(), PIN_FILE)


def pin_valid(pin):
    return bool(re.fullmatch(r"\d{6}", str(pin or "")))


def _pin_hash(pin, salt_hex, it=PIN_ITER):
    return hashlib.pbkdf2_hmac("sha256", str(pin).encode("utf-8"), bytes.fromhex(salt_hex), int(it)).hex()


def pin_is_set():
    d = _rj(pin_path(), {}) or {}
    return isinstance(d, dict) and bool(d.get("hash"))


def pin_set(pin):
    if not pin_valid(pin):
        raise ValueError("Die PIN muss genau 6 Ziffern haben.")
    salt = os.urandom(16).hex()
    _wj(pin_path(), {"salt": salt, "iter": PIN_ITER, "hash": _pin_hash(pin, salt),
                     "stand": time.strftime("%Y-%m-%d %H:%M:%S")})


def pin_import_new():
    """PIN aus dem Setup (Klartext-Datei) uebernehmen und die Datei loeschen."""
    p = os.path.join(_base_dir(), PIN_NEW_FILE)
    if not os.path.exists(p):
        return False
    ok = False
    try:
        with open(p, encoding="utf-8-sig") as fh:
            pin = fh.read().strip()
        if pin_valid(pin):
            pin_set(pin)
            ok = True
            print("[GERAETE] PIN aus dem Setup uebernommen")
    except Exception as exc:
        print("[GERAETE] PIN-Datei: %s" % exc)
    try:
        os.remove(p)
    except Exception:
        pass
    return ok


def pin_check(pin):
    """-> (ok, meldung). Zaehlt Fehlversuche, sperrt nach PIN_MAX_FAILS."""
    import hmac as _hmac
    now = time.time()
    if now < _PIN["until"]:
        return False, "Zu viele falsche PINs - gesperrt fuer %d s" % int(_PIN["until"] - now + 1)
    d = _rj(pin_path(), {}) or {}
    if not d.get("hash"):
        return False, "Es ist noch keine PIN festgelegt (am PC auf der Seite Geraete)."
    if not str(pin or "").strip():
        return False, "Bitte die 6-stellige PIN eingeben."
    try:
        good = _hmac.compare_digest(_pin_hash(str(pin or ""), d["salt"], d.get("iter", PIN_ITER)), d["hash"])
    except Exception:
        good = False
    if good and pin_valid(pin):
        _PIN["fails"] = 0
        return True, "ok"
    _PIN["fails"] += 1
    if _PIN["fails"] >= PIN_MAX_FAILS:
        _PIN["fails"] = 0
        _PIN["until"] = now + PIN_LOCK_S
        return False, "PIN falsch - %d Fehlversuche, gesperrt fuer %d Minuten" % (PIN_MAX_FAILS, PIN_LOCK_S // 60)
    return False, "PIN falsch (noch %d Versuche)" % (PIN_MAX_FAILS - _PIN["fails"])


def pin_dialog(parent, title, text, confirm=False):
    """Modales PIN-Fenster (6 Ziffern, verdeckt). -> PIN oder None."""
    A = APPLE
    F = A.get("font", "Segoe UI")
    top = tk.Toplevel(parent)
    top.title(title)
    top.configure(bg=A["card"])
    top.resizable(False, False)
    try:
        top.transient(parent.winfo_toplevel())
    except Exception:
        pass
    res = {"pin": None}
    tk.Label(top, text=title, bg=A["card"], fg="#FFFFFF", font=(F, 13, "bold")).pack(anchor="w", padx=18, pady=(14, 2))
    tk.Label(top, text=text, bg=A["card"], fg=A["label2"], font=(F, 10), justify="left",
             wraplength=340).pack(anchor="w", padx=18, pady=(0, 8))
    vcmd = (top.register(lambda P: len(P) <= 6 and (P == "" or P.isdigit())), "%P")
    vars_ = []
    for lbl in (("PIN", "PIN wiederholen") if confirm else ("PIN",)):
        tk.Label(top, text=lbl, bg=A["card"], fg="#FFFFFF", font=(F, 10)).pack(anchor="w", padx=18)
        v = tk.StringVar()
        e = tk.Entry(top, textvariable=v, show="●", width=12, justify="center", font=(F, 18),
                     bg=A["fill"], fg="#FFFFFF", insertbackground="#FFFFFF", relief="flat",
                     validate="key", validatecommand=vcmd)
        e.pack(anchor="w", padx=18, pady=(2, 8), ipady=4)
        vars_.append((v, e))
    msg = tk.Label(top, text="", bg=A["card"], fg=A.get("red", "#FF453A"), font=(F, 9, "bold"))
    msg.pack(anchor="w", padx=18)

    def ok(_e=None):
        p = vars_[0][0].get()
        if not pin_valid(p):
            msg.configure(text="Genau 6 Ziffern eingeben.")
            return
        if confirm and vars_[1][0].get() != p:
            msg.configure(text="Die beiden PINs sind verschieden.")
            return
        res["pin"] = p
        top.destroy()

    row = tk.Frame(top, bg=A["card"])
    row.pack(fill="x", padx=18, pady=(6, 14))
    ttk.Button(row, text="OK", style="Accent.TButton", command=ok).pack(side="right")
    ttk.Button(row, text="Abbrechen", command=top.destroy).pack(side="right", padx=6)
    top.bind("<Return>", ok)
    top.bind("<Escape>", lambda _e: top.destroy())
    try:
        top.update_idletasks()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        top.geometry("+%d+%d" % (px + 80, py + 80))
        top.grab_set()
    except Exception:
        pass
    vars_[0][1].focus_set()
    top.wait_window()
    return res["pin"]


class DevicesPage(tk.Frame):
    """Seite 'Geraete': jedes Geraet einzeln aktivieren oder deaktivieren."""

    def __init__(self, parent, app):
        A = APPLE
        super().__init__(parent, bg=A["bg"])
        self.app = app
        F = A.get("font", "Segoe UI")
        self.F = F
        hdr = tk.Frame(self, bg=A["bg"])
        hdr.pack(fill="x")
        tk.Label(hdr, text="Ger\u00e4te", bg=A["bg"], fg="#FFFFFF", font=(F, 22, "bold")).pack(
            side="left", padx=(14, 10), pady=(10, 4))
        tk.Label(hdr, text="Seiten einzeln aktivieren oder deaktivieren", bg=A["bg"], fg=A["label2"],
                 font=(F, 10)).pack(side="left", pady=(18, 4))
        self.sum = tk.Label(hdr, text="", bg=A["bg"], fg=A["label2"], font=(F, 10, "bold"))
        self.sum.pack(side="right", padx=16, pady=(18, 4))
        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, padx=8, pady=4)
        # ---- Schnellwahl
        bar = ttk.Frame(body)
        bar.pack(fill="x", padx=6, pady=(4, 2))
        ttk.Button(bar, text="Alle aktivieren", style="Accent.TButton",
                   command=lambda: self.set_all(True)).pack(side="left", padx=(2, 6))
        ttk.Button(bar, text="Alle deaktivieren", command=lambda: self.set_all(False)).pack(side="left")
        # v1.19.0: PIN-Schutz
        pbar = ttk.Frame(body)
        pbar.pack(fill="x", padx=6, pady=(6, 2))
        self.lock_lbl = tk.Label(pbar, text="", bg=A["bg"], fg=A["label2"], font=(F, 10, "bold"))
        self.lock_lbl.pack(side="left", padx=(4, 10))
        self.lock_btn = ttk.Button(pbar, text="Sperren", command=self.lock_now)
        self.lock_btn.pack(side="left", padx=(0, 6))
        ttk.Button(pbar, text="PIN \u00e4ndern", command=self.change_pin).pack(side="left")
        self.is_open = False              # v1.19.1: Seite erst nach PIN sichtbar
        self.cover = None
        self._asking = False
        # ---- Liste
        lf = ttk.LabelFrame(body, text="Ger\u00e4te")
        lf.pack(fill="x", padx=6, pady=6)
        lf.grid_columnconfigure(1, weight=1)
        self.vars = {}
        self.state_lbl = {}
        self.busy = False
        for i, (key, cls, label, _opts, effect) in enumerate(DEVICE_DEFS):
            r = i * 2
            col = app._icon_col.get(label, APPLE["gray"])
            try:
                ico = apple_icon(col, 30, glyph=label)
                tk.Label(lf, image=ico, bg=A["bg"]).grid(row=r, column=0, rowspan=2, padx=(10, 10),
                                                       pady=(8, 8), sticky="w")
            except Exception:
                pass
            sub = APPLE_TITLES.get(cls.__name__, ("", ""))[1]
            ttk.Label(lf, text=label, font=(F, 11, "bold")).grid(row=r, column=1, sticky="sw", pady=(8, 0))
            ttk.Label(lf, text=sub, foreground=A["label2"], font=(F, 9)).grid(row=r + 1, column=1, sticky="nw",
                                                                            pady=(0, 8))
            st = ttk.Label(lf, text="", font=(F, 9, "bold"))
            st.grid(row=r, column=2, rowspan=2, sticky="e", padx=8)
            self.state_lbl[key] = st
            v = tk.BooleanVar(value=app._dev_cfg.get(key, True))
            self.vars[key] = v
            ttk.Checkbutton(lf, text="", variable=v,
                            command=lambda k=key: self.toggle(k)).grid(row=r, column=3, rowspan=2,
                                                                     sticky="e", padx=(4, 12))
            if i < len(DEVICE_DEFS) - 1:
                tk.Frame(lf, bg=A["sep"], height=1).grid(row=r + 1, column=1, columnspan=3, sticky="sew")
        # ---- Hinweise
        hf = ttk.LabelFrame(body, text="Was deaktivieren bewirkt")
        hf.pack(fill="x", padx=6, pady=6)
        for t in ("Die Seite in der Seitenleiste und die Kachel auf der \u00dcbersicht verschwinden.",
                  "Das Ger\u00e4t wird nicht geladen: keine Verbindung, keine automatische Abfrage, keine "
                  "Erreichbarkeitspr\u00fcfung, kein offener Port.",
                  "Die Einstellungen des Ger\u00e4ts (IP-Adresse, Zugangsdaten ...) bleiben gespeichert und gelten "
                  "beim Aktivieren sofort wieder.",
                  "Die Auswahl wirkt sofort und bleibt nach einem Neustart erhalten."):
            ttk.Label(hf, text="\u2022  " + t, wraplength=640, justify="left").pack(anchor="w", padx=8, pady=2)
        self.refresh()

    def refresh(self):
        on = 0
        for key in DEVICE_KEYS:
            act = self.app._devmods.get(key) is not None
            on += 1 if act else 0
            try:
                self.vars[key].set(act)
            except Exception:
                pass
            lbl = self.state_lbl.get(key)
            if lbl is not None:
                lbl.configure(text="aktiv" if act else "deaktiviert",
                              foreground=APPLE["green"] if act else APPLE["label2"])
        self.sum.configure(text="%d von %d aktiv" % (on, len(DEVICE_KEYS)))

    # ---- v1.19.1: PIN beim Oeffnen der Seite (Seite ohne PIN nicht sichtbar) ----
    def make_cover(self, outer):
        """Sperrflaeche ueber der ganzen Seite (liegt im Reiter-Rahmen)."""
        A = APPLE
        F = self.F
        cv = tk.Frame(outer, bg=A["bg"])
        box = tk.Frame(cv, bg=A["bg"])
        box.place(relx=0.5, rely=0.38, anchor="center")
        tk.Label(box, text="\U0001F512", bg=A["bg"], fg="#FFFFFF", font=(F, 40)).pack()
        tk.Label(box, text="Ger\u00e4te - gesperrt", bg=A["bg"], fg="#FFFFFF", font=(F, 18, "bold")).pack(pady=(6, 2))
        tk.Label(box, text="Diese Seite \u00f6ffnet sich nur mit der 6-stelligen PIN.", bg=A["bg"], fg=A["label2"],
                 font=(F, 10)).pack(pady=(0, 12))
        ttk.Button(box, text="PIN eingeben", style="Accent.TButton", command=self.open_page).pack()
        self.cover = cv
        self._show_cover(True)

    def _show_cover(self, on):
        if self.cover is None:
            return
        if on:
            self.cover.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.cover.lift()
        else:
            self.cover.place_forget()

    def _leave(self):
        try:
            self.app.main_nb.select(self.app._ov_page)
        except Exception:
            pass

    def open_page(self):
        """v1.20.0: gemeinsames PIN-Tor (Geraete, Handy-App, Info & Update)."""
        self.app.pin_gate_ask()

    def _open_page_alt(self):
        """(bis 1.19.1) Wird beim Oeffnen des Reiters aufgerufen: PIN fragen, sonst zurueck."""
        if self.is_open or self._asking:
            return
        self._asking = True
        try:
            if not pin_is_set():
                p = pin_dialog(self, "PIN festlegen", "F\u00fcr die Seite Ger\u00e4te ist noch keine PIN festgelegt. "
                               "Bitte jetzt eine 6-stellige PIN festlegen - danach \u00f6ffnet sich diese Seite nur noch "
                               "mit dieser PIN (auch in der Handy-App).", confirm=True)
                if not p:
                    self._leave()
                    return
                try:
                    pin_set(p)
                    self.app.toast("PIN festgelegt.", "ok")
                except Exception as exc:
                    self.app.toast("PIN nicht gespeichert: %s" % _short(exc), "bad")
                    self._leave()
                    return
            else:
                p = pin_dialog(self, "Ger\u00e4te \u00f6ffnen", "Die Seite Ger\u00e4te ist mit einer PIN gesch\u00fctzt.")
                if p is None:
                    self._leave()
                    return
                ok, msg = pin_check(p)
                if not ok:
                    self.app.toast(msg, "bad")
                    self._leave()
                    return
            self.is_open = True
            self.refresh()
            self._show_cover(False)
            self._lock_tick()
        finally:
            self._asking = False

    def lock_page(self):
        """Beim Verlassen des Reiters: wieder sperren."""
        self.is_open = False
        self._show_cover(True)
        self._lock_tick()

    def lock_now(self):
        self.app.pin_gate_lock()
        self._leave()

    def unlocked(self):
        return self.is_open

    def change_pin(self):
        if pin_is_set():
            old = pin_dialog(self, "PIN \u00e4ndern", "Bisherige PIN eingeben.")
            if old is None:
                return
            ok, msg = pin_check(old)
            if not ok:
                self.app.toast(msg, "bad")
                return
        new = pin_dialog(self, "Neue PIN", "Neue 6-stellige PIN festlegen.", confirm=True)
        if not new:
            return
        try:
            pin_set(new)
            self.app.toast("Neue PIN gespeichert.", "ok")
        except Exception as exc:
            self.app.toast("PIN nicht gespeichert: %s" % _short(exc), "bad")

    def _lock_tick(self):
        try:
            if self.is_open:
                self.lock_lbl.configure(text="\U0001F513  Entsperrt - beim Wechsel auf eine andere Seite wird wieder gesperrt",
                                        fg=APPLE.get("green", "#30D158"))
            else:
                self.lock_lbl.configure(text="\U0001F512  Gesperrt", fg=APPLE["label2"])
        except Exception:
            pass

    def toggle(self, key):
        if self.busy:
            self.refresh()
            return
        if not self.is_open:
            self.refresh()
            return
        self.busy = True
        try:
            self.app.set_device(key, bool(self.vars[key].get()))
        finally:
            self.busy = False
            self.refresh()

    def set_all(self, on):
        if self.busy:
            return
        if not self.is_open:
            return
        self.busy = True
        n = 0
        try:
            for key in DEVICE_KEYS:
                if (self.app._devmods.get(key) is not None) != on:
                    if self.app.set_device(key, on, quiet=True):
                        n += 1
        finally:
            self.busy = False
            self.refresh()
        if n:
            self.app.toast("%d Ger\u00e4t%s %s." % (n, "" if n == 1 else "e",
                                                  "aktiviert" if on else "deaktiviert"), "ok")
        else:
            self.app.toast("Alle Ger\u00e4te sind schon %s." % ("aktiv" if on else "deaktiviert"))


# ---------------------------------------------------------------------------
# v1.15.0  STARTBILD (Splash) - wie PA CAD: 480 x 230, dunkel, blauer Balken,
#  "Pfeiffer Audio", Programmname gross, "wird gestartet ...", Version rechts.
# ---------------------------------------------------------------------------
SPLASH_MIN_S = 1.2


def _splash_family(root):
    try:
        import tkinter.font as tkfont
        fams = set(tkfont.families(root))
    except Exception:
        fams = set()
    for f in ("Segoe UI", "Segoe UI Variable Text", "Helvetica Neue", "Arial", "DejaVu Sans"):
        if f in fams:
            return f
    return "TkDefaultFont"


def show_start_splash(root):
    """Startbild als randloses Fenster in der Bildschirmmitte; liefert das Fenster."""
    import tkinter.font as tkfont
    W, H = 480, 230
    sp = tk.Toplevel(root)
    sp.overrideredirect(True)
    try:
        sp.attributes("-topmost", True)
    except Exception:
        pass
    try:
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    except Exception:
        sw, sh = 1280, 1024
    sp.geometry("%dx%d+%d+%d" % (W, H, max(0, (sw - W) // 2), max(0, (sh - H) // 2)))
    cv = tk.Canvas(sp, width=W, height=H, bg="#1b202b", highlightthickness=0, bd=0)
    cv.pack(fill="both", expand=True)
    fam = _splash_family(root)

    def text(x, baseline, s, size, color, bold=False, spacing=0.0, anchor="w"):
        f = tkfont.Font(root=root, family=fam, size=size, weight="bold" if bold else "normal")
        desc = f.metrics("descent")
        if spacing and anchor == "w":
            xx = float(x)
            for ch in s:
                cv.create_text(xx, baseline + desc, text=ch, font=f, fill=color, anchor="sw")
                xx += f.measure(ch) + spacing
        else:
            cv.create_text(x, baseline + desc, text=s, font=f, fill=color, anchor="s" + anchor[-1])
        return f

    cv.create_rectangle(0, 0, W, 6, fill="#0a84ff", width=0)
    text(30, 50, "Pfeiffer Audio", 15, "#0a84ff", bold=True, spacing=1.5)
    cv.create_line(30, 64, 450, 64, fill="#2c3444")
    text(28, 118, APP_NAME, 28, "#ffffff", bold=True)
    text(30, 146, "Studio-Steuerung: Beamer, Mics, Steckdosen, Netzwerk", 10, "#9aa4b5")
    text(30, 198, "wird gestartet ...", 10, "#6cb6ff")
    text(450, 199, "Version %s" % VERSION, 10, "#5b6578", anchor="e")
    text(30, 221, "\u00a9 2026 T. Pfeiffer  -  Nutzung nur mit Lizenz", 7, "#5b6578")
    sp._fonts_keep = True
    try:
        sp.update_idletasks()
        sp.update()
    except Exception:
        pass
    return sp


# ---------------------------------------------------------------------------
# v1.17.0  HANDY-APP (wie PA Schematic, PA CAD, PA Rechnung)
#  Das Programm stellt die Handy-App selbst im WLAN bereit. Am iPhone wird sie
#  per QR-Code geoeffnet und mit "Teilen > Zum Home-Bildschirm" abgelegt - sie
#  laeuft nicht ab und braucht keine Installation. Alles geht ueber das
#  Programm am PC: dieselben Geraete, Einstellungen und Verbindungen; jede
#  Aenderung am Handy steht sofort am PC und umgekehrt.
#  Die Geraeteseiten werden aus der Oberflaeche am PC gespiegelt (Knoepfe,
#  Schalter, Auswahlen, Werte, Tabellen) - neue Funktionen am PC stehen damit
#  ohne eigenes Handy-Update auch am Handy zur Verfuegung.
#  Zugriff nur mit Zugriffscode (im Link / QR-Code). Kennwortfelder werden nie
#  uebertragen.
# ---------------------------------------------------------------------------
import http.server as _hs
import socketserver as _ss
import urllib.parse as _up
import secrets as _secrets

MOBILE_CFG_NAME = "handy_config.json"
MOBILE_PORT_DEFAULT = 8787


def mobile_cfg_path():
    return os.path.join(_base_dir(), MOBILE_CFG_NAME)


def mobile_load_cfg():
    c = _rj(mobile_cfg_path(), {}) or {}
    if not isinstance(c, dict):
        c = {}
    changed = False
    if not c.get("code"):
        c["code"] = _secrets.token_urlsafe(9)
        changed = True
    try:
        c["port"] = int(c.get("port") or MOBILE_PORT_DEFAULT)
    except Exception:
        c["port"] = MOBILE_PORT_DEFAULT
    if "auto" not in c:
        c["auto"] = True
        changed = True
    if changed:
        mobile_save_cfg(c)
    return c


def mobile_save_cfg(c):
    try:
        _wj(mobile_cfg_path(), c)
    except Exception as exc:
        print("[HANDY] Speichern fehlgeschlagen: %s" % exc)


def mobile_local_ip():
    """IPv4 im LAN (die Adresse, ueber die das Handy den PC erreicht)."""
    best = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("192.168.255.255", 1))
        best = s.getsockname()[0]
        s.close()
    except Exception:
        pass
    if not best or best.startswith("127."):
        try:
            for a in socket.gethostbyname_ex(socket.gethostname())[2]:
                if not a.startswith("127."):
                    best = a
                    break
        except Exception:
            pass
    return best or "127.0.0.1"


def _tk_color(w, opt):
    try:
        c = str(w.cget(opt))
    except Exception:
        return ""
    if not c:
        return ""
    if c.startswith("#") and len(c) in (4, 7):
        return c
    try:
        r, g, b = w.winfo_rgb(c)
        return "#%02x%02x%02x" % (r // 256, g // 256, b // 256)
    except Exception:
        return ""


def _w_text(w):
    t = ""
    try:
        t = str(w.cget("text"))
    except Exception:
        pass
    if not t:
        try:
            tv = str(w.cget("textvariable"))
            if tv:
                t = str(w.getvar(tv))
        except Exception:
            pass
    return t


def _w_disabled(w):
    try:
        if hasattr(w, "instate"):
            return bool(w.instate(["disabled"]))
    except Exception:
        pass
    try:
        return str(w.cget("state")) == "disabled"
    except Exception:
        return False


class MobileMirror(object):
    """Liest eine Geraeteseite als Abschnitte/Zeilen/Elemente (im Tk-Thread)."""
    MAX_ITEMS = 900

    def __init__(self):
        self.reg = {}          # id -> widget (fuer Aktionen)
        self.n = 0

    def _id(self, w):
        i = str(w)
        self.reg[i] = w
        return i

    def _managed(self, w):
        try:
            return w.winfo_manager() != ""
        except Exception:
            return False

    def snapshot(self, root):
        self.n = 0
        secs = []
        cur = {"title": "", "rows": []}
        secs.append(cur)
        self._walk(root, secs, cur, 0)
        return [s for s in secs if s["rows"]]

    def _item(self, w):
        cls = w.winfo_class()
        if type(w).__name__ == "RelayToggle":
            on = bool(getattr(w, "state", False))
            return {"t": "relay", "id": self._id(w), "text": "Relais %s" % getattr(w, "index", "?"), "on": on}
        if cls in ("TLabel", "Label"):
            t = _w_text(w).strip()
            if not t:
                return None
            return {"t": "label", "text": t[:400],
                    "c": _tk_color(w, "foreground") or _tk_color(w, "fg")}
        if cls in ("TButton", "Button"):
            t = _w_text(w).strip()
            if not t:
                return None
            pc = t.endswith("...") or t.endswith("…")
            return {"t": "button", "id": self._id(w), "text": t, "off": _w_disabled(w) or pc, "pc": pc}
        if cls in ("TCheckbutton", "Checkbutton"):
            on = False
            try:
                if hasattr(w, "instate"):
                    on = bool(w.instate(["selected"]))
                else:
                    v = str(w.cget("variable"))
                    on = str(w.getvar(v)) in ("1", "True", "true") if v else False
            except Exception:
                pass
            return {"t": "check", "id": self._id(w), "text": _w_text(w), "on": on, "off": _w_disabled(w)}
        if cls in ("TRadiobutton", "Radiobutton"):
            on = False
            try:
                on = bool(w.instate(["selected"])) if hasattr(w, "instate") else False
            except Exception:
                pass
            return {"t": "check", "id": self._id(w), "text": _w_text(w), "on": on, "off": _w_disabled(w), "radio": True}
        if cls == "TCombobox":
            try:
                vals = [str(x) for x in (w.cget("values") or ())]
            except Exception:
                vals = []
            return {"t": "combo", "id": self._id(w), "val": w.get(), "vals": vals[:200], "off": _w_disabled(w)}
        if cls in ("TEntry", "Entry", "TSpinbox", "Spinbox"):
            try:
                if str(w.cget("show")):
                    return {"t": "label", "text": "••••••  (Kennwort - nur am PC)", "c": "#8e8e93"}
            except Exception:
                pass
            try:
                v = w.get()
            except Exception:
                v = ""
            ro = False
            try:
                ro = str(w.cget("state")) in ("readonly", "disabled")
            except Exception:
                pass
            return {"t": "entry", "id": self._id(w), "val": v, "off": ro}
        if cls in ("TScale", "Scale"):
            try:
                return {"t": "scale", "id": self._id(w), "val": float(w.get()),
                        "min": float(w.cget("from")), "max": float(w.cget("to")), "off": _w_disabled(w)}
            except Exception:
                return None
        if cls == "Treeview":
            try:
                cols = list(w.cget("columns") or ())
                heads = [w.heading(c, "text") or c for c in cols]
                rows = []
                for iid in list(w.get_children(""))[:60]:
                    it = w.item(iid)
                    vals = [str(x) for x in (it.get("values") or [])]
                    tx = str(it.get("text") or "")
                    rows.append(([tx] if tx else []) + vals)
                if any(str(w.item(i).get("text") or "") for i in list(w.get_children(""))[:5]):
                    heads = [w.heading("#0", "text") or ""] + heads
                return {"t": "table", "head": heads, "rows": rows}
            except Exception:
                return None
        if cls == "Text":
            try:
                txt = w.get("end-26l", "end").strip()
                if txt:
                    return {"t": "text", "text": txt[-4000:]}
            except Exception:
                pass
            return None
        return None

    def _walk(self, w, secs, cur, depth):
        if self.n > self.MAX_ITEMS or depth > 40:
            return cur
        try:
            kids = [k for k in w.winfo_children() if self._managed(k)]
        except Exception:
            return cur
        # Reihenfolge: grid nach Zeile/Spalte, sonst Erzeugung
        def gkey(k):
            try:
                if k.winfo_manager() == "grid":
                    gi = k.grid_info()
                    return (0, int(gi.get("row", 0)), int(gi.get("column", 0)))
            except Exception:
                pass
            return (1, 0, 0)
        grid_kids = sorted([k for k in kids if gkey(k)[0] == 0], key=gkey)
        other = [k for k in kids if gkey(k)[0] == 1]
        order = other if not grid_kids else (grid_kids + other)
        row, last_r = [], None
        for k in order:
            cls = k.winfo_class()
            if cls in ("TLabelframe", "Labelframe"):
                if row:
                    cur["rows"].append(row)
                    row = []
                title = _w_text(k).strip()
                sec = {"title": title, "rows": []}
                secs.append(sec)
                self._walk(k, secs, sec, depth + 1)
                cur = {"title": "", "rows": []}
                secs.append(cur)
                continue
            it = self._item(k)
            if it is not None:
                self.n += 1
                rk = None
                try:
                    if k.winfo_manager() == "grid":
                        rk = int(k.grid_info().get("row", 0))
                    elif k.winfo_manager() == "pack" and k.pack_info().get("side") in ("left", "right"):
                        rk = "h"
                except Exception:
                    rk = None
                if row and (rk is None or rk != last_r):
                    cur["rows"].append(row)
                    row = []
                row.append(it)
                last_r = rk
                if rk is None:
                    cur["rows"].append(row)
                    row = []
                continue
            if row:
                cur["rows"].append(row)
                row, last_r = [], None
            cur = self._walk(k, secs, cur, depth + 1)
        if row:
            cur["rows"].append(row)
        return cur

    def act(self, wid, op, val):
        w = self.reg.get(wid)
        if w is None:
            try:
                w = _STUDIO[0].nametowidget(wid)
            except Exception:
                return "Element nicht mehr vorhanden - Seite neu laden"
        cls = w.winfo_class()
        if type(w).__name__ == "RelayToggle":
            w.on_click(w.index)
            return "ok"
        if cls in ("TButton", "Button", "TCheckbutton", "Checkbutton", "TRadiobutton", "Radiobutton"):
            if _w_disabled(w):
                return "gesperrt"
            w.invoke()
            return "ok"
        if cls == "TCombobox":
            w.set(str(val))
            w.event_generate("<<ComboboxSelected>>")
            return "ok"
        if cls in ("TEntry", "Entry", "TSpinbox", "Spinbox"):
            w.delete(0, "end")
            w.insert(0, str(val))
            for ev in ("<Return>", "<FocusOut>", "<KeyRelease>"):
                try:
                    w.event_generate(ev)
                except Exception:
                    pass
            return "ok"
        if cls in ("TScale", "Scale"):
            v = float(val)
            w.set(v)
            try:
                cmd = str(w.cget("command"))
                if cmd and cls == "TScale":
                    w.tk.call(cmd, v)
            except Exception:
                pass
            return "ok"
        return "nicht bedienbar"


# ---------------------------------------------------------------------------
# v1.20.0  iPhone-App (Studio Control iOS) UEBER DAS NETZWERK AKTUALISIEREN
#   Das Programm liefert die iPhone-App im WLAN aus (Server der Handy-App, Port
#   8787, ohne Zugriffscode, nur lesend):
#     /ios/                    Seite mit "Mit SideStore installieren"
#     /ios/version.json        Version/Build (wie im GitHub-Release)
#     /ios/apps.json           Quelle fuer SideStore/AltStore (zeigt auf den PC)
#     /ios/StudioControl_iOS.ipa
#   Die IPA kommt mit jedem Programm-Update mit (Unterordner ios). Eine neuere
#   kann unter "Handy-App" von GitHub geholt oder als Datei gewaehlt werden
#   (Dokumente\Studio Control App\Programm\iPhone-App). Die iPhone-App (ab
#   1.5.0) findet den PC selbst und holt ihre Updates von hier.
# ---------------------------------------------------------------------------
IOS_IPA = "StudioControl_iOS.ipa"
IOS_GH = "https://github.com/peterkloepple/test/releases/download/studio-ios-latest/"
_IOS_CACHE = {}


def ios_user_dir():
    return os.path.join(sc_app_dir(), "iPhone-App")


def ios_ipa_info(p):
    """Version/Build aus der IPA (Payload/*.app/Info.plist) + Notizen aus version.json daneben."""
    try:
        st = os.stat(p)
    except Exception:
        return None
    key = (p, st.st_mtime, st.st_size)
    if key in _IOS_CACHE:
        return _IOS_CACHE[key]
    info = None
    try:
        import plistlib
        with _zipfile.ZipFile(p) as z:
            n = next(x for x in z.namelist() if re.match(r"^Payload/[^/]+\.app/Info\.plist$", x))
            pl = plistlib.loads(z.read(n))
        info = {"version": str(pl.get("CFBundleShortVersionString", "")), "build": int(str(pl.get("CFBundleVersion", "0")) or 0),
                "bundle": str(pl.get("CFBundleIdentifier", "")), "size": st.st_size, "path": p,
                "date": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime)), "notes": ""}
        vj = _rj(os.path.join(os.path.dirname(p), "version.json"), {}) or {}
        if str(vj.get("version", "")) == info["version"]:
            info["notes"] = str(vj.get("notes", ""))
            info["date"] = str(vj.get("date", info["date"]))
    except Exception as exc:
        print("[IOS] %s unlesbar: %s" % (p, exc))
        info = None
    _IOS_CACHE[key] = info
    return info


def ios_package():
    """Die neueste verfuegbare iPhone-App (Programmpaket oder eigener Ordner) -> info oder None."""
    cands = []
    p = find_doc(os.path.join("ios", IOS_IPA))
    if p:
        cands.append(p)
    up = os.path.join(ios_user_dir(), IOS_IPA)
    if os.path.isfile(up):
        cands.append(up)
    best = None
    for c in cands:
        i = ios_ipa_info(c)
        if i and (best is None or i["build"] > best["build"]):
            best = i
    return best


def ios_version_json(info, base):
    return {"version": info["version"], "build": info["build"], "date": info["date"], "notes": info["notes"],
            "ipa": base + IOS_IPA, "page": base, "source": base + "apps.json",
            "server": "%s %s" % (APP_NAME, VERSION), "size": info["size"]}


def ios_apps_json(info, base):
    v = {"version": info["version"], "buildVersion": str(info["build"]), "date": info["date"].replace(" ", "T") + ":00",
         "localizedDescription": info["notes"] or "Studio Control %s vom PC-Programm" % info["version"],
         "downloadURL": base + IOS_IPA, "size": info["size"]}
    app = {"name": "Studio", "bundleIdentifier": info["bundle"] or "de.tpfeiffer.studiocontrol",
           "developerName": "T. Pfeiffer", "subtitle": "Studio-Steuerung (vom PC)",
           "localizedDescription": "Studio Control fuer das iPhone - Updates kommen vom Windows-Programm im WLAN.",
           "iconURL": base + "icon.png", "tintColor": "0A84FF", "category": "utilities", "screenshotURLs": [],
           "versions": [v], "version": v["version"], "versionDate": v["date"],
           "versionDescription": v["localizedDescription"], "downloadURL": v["downloadURL"], "size": v["size"]}
    return {"name": "Studio Control (PC)", "identifier": "de.tpfeiffer.studiocontrol.pc", "subtitle": "T. Pfeiffer",
            "sourceURL": base + "apps.json", "apps": [app], "news": []}


def ios_page_html(info, base):
    import html as _h
    if not info:
        body = "<p>In diesem Programm ist keine iPhone-App enthalten.</p>"
    else:
        from urllib.parse import quote
        ipa = quote(base + IOS_IPA, safe="")
        src = quote(base + "apps.json", safe="")
        body = ("<h2>Studio Control %s <small>(Build %d)</small></h2><p>%s</p>"
                "<p><a class='b' href='sidestore://install?url=%s'>Mit SideStore installieren</a></p>"
                "<p><a class='b g' href='sidestore://source?url=%s'>Quelle vom PC zu SideStore hinzuf&uuml;gen</a></p>"
                "<p><a href='%s'>IPA-Datei laden</a></p>") % (
            _h.escape(info["version"]), info["build"], _h.escape(info["notes"] or ""), ipa, src, _h.escape(base + IOS_IPA))
    return ("<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'>"
            "<title>Studio Control iOS</title><style>body{font-family:-apple-system,sans-serif;background:#000;color:#fff;"
            "padding:20px}a{color:#0A84FF}.b{display:inline-block;background:#0A84FF;color:#fff;padding:12px 18px;"
            "border-radius:12px;text-decoration:none;font-weight:600}.g{background:#30D158}small{color:#8e8e93}</style>"
            "</head><body><p style='color:#0A84FF;font-weight:700'>Pfeiffer Audio</p>%s<p><small>%s %s - &copy; 2026 "
            "T. Pfeiffer - Nutzung nur mit Lizenz</small></p></body></html>") % (body, APP_NAME, VERSION)


def ios_fetch_github():
    """Neueste iPhone-App aus dem GitHub-Release in den eigenen Ordner holen -> (ok, meldung)."""
    if not EP_HAVE_HTTP:
        return False, "Modul 'requests' fehlt"
    d = ios_user_dir()
    os.makedirs(d, exist_ok=True)
    try:
        r = _ep_requests.get(IOS_GH + "version.json", timeout=20)
        r.raise_for_status()
        vj = r.json()
        cur = ios_package()
        if cur and int(vj.get("build", 0)) <= cur["build"]:
            return True, "Schon aktuell: iPhone-App %s (Build %d)." % (cur["version"], cur["build"])
        tmp = os.path.join(d, IOS_IPA + ".neu")
        with _ep_requests.get(IOS_GH + IOS_IPA, timeout=120, stream=True) as rr:
            rr.raise_for_status()
            with open(tmp, "wb") as fh:
                for ch in rr.iter_content(1 << 16):
                    fh.write(ch)
        info = ios_ipa_info(tmp)
        if not info:
            os.remove(tmp)
            return False, "Heruntergeladene Datei ist keine gueltige iPhone-App."
        os.replace(tmp, os.path.join(d, IOS_IPA))
        _wj(os.path.join(d, "version.json"), vj)
        return True, "iPhone-App %s (Build %s) geholt - das iPhone kann jetzt aktualisieren." % (vj.get("version"), vj.get("build"))
    except Exception as exc:
        return False, "GitHub nicht erreichbar: %s" % _short(exc)


def ios_import_file(src):
    info = ios_ipa_info(src)
    if not info:
        return False, "Keine gueltige iPhone-App (.ipa)."
    d = ios_user_dir()
    os.makedirs(d, exist_ok=True)
    _shutil.copyfile(src, os.path.join(d, IOS_IPA))
    vj = os.path.join(os.path.dirname(src), "version.json")
    if os.path.isfile(vj):
        _shutil.copyfile(vj, os.path.join(d, "version.json"))
    return True, "iPhone-App %s (Build %d) uebernommen." % (info["version"], info["build"])


class MobileServer(object):
    def __init__(self, app):
        self.app = app
        self.cfg = mobile_load_cfg()
        self.httpd = None
        self.th = None
        self.err = ""
        self.mirror = MobileMirror()
        self.last_seen = 0.0
        self.clients = {}
        self.tokens = {}                 # v1.19.1: Geraete-Seite entsperrt (Token -> Ablauf)

    # ---- v1.19.1: Seite Geraete am Handy nur mit PIN (Token, 10 Min. gleitend)
    def tok_new(self):
        t = _secrets.token_hex(16)
        now = time.time()
        self.tokens = {k: v for k, v in self.tokens.items() if v > now}
        self.tokens[t] = now + 600
        return t

    def tok_ok(self, t):
        now = time.time()
        if t and self.tokens.get(t, 0) > now:
            self.tokens[t] = now + 600
            return True
        return False

    # ---- Tk-Thread-Aufruf aus dem Server-Thread
    def call(self, fn, timeout=6.0):
        ev = threading.Event()
        box = {}

        def run():
            try:
                box["r"] = fn()
            except Exception as exc:
                box["e"] = exc
            ev.set()
        try:
            self.app.after(0, run)
        except Exception as exc:
            raise RuntimeError("Programm nicht bereit: %s" % exc)
        if not ev.wait(timeout):
            raise TimeoutError("Das Programm am PC antwortet gerade nicht (Rueckfrage am PC offen?)")
        if "e" in box:
            raise box["e"]
        return box.get("r")

    def running(self):
        return self.httpd is not None

    def url(self):
        return "http://%s:%d/?k=%s" % (mobile_local_ip(), self.cfg["port"], self.cfg["code"])

    def start(self):
        if self.httpd:
            return True
        srv = self

        class H(_hs.BaseHTTPRequestHandler):
            server_version = "StudioControl"

            def log_message(self, *a):
                pass

            def _ok(self):
                q = _up.parse_qs(_up.urlsplit(self.path).query)
                k = (q.get("k") or [""])[0]
                if not k:
                    for part in (self.headers.get("Cookie") or "").split(";"):
                        p = part.strip()
                        if p.startswith("sck="):
                            k = p[4:]
                if not k:
                    k = self.headers.get("X-SC-Key") or ""
                return _secrets.compare_digest(k, srv.cfg["code"])

            def _send(self, code, body, ctype="application/json; charset=utf-8", extra=None):
                if isinstance(body, str):
                    body = body.encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(body)

            def _json(self, obj, code=200):
                self._send(code, json.dumps(obj, ensure_ascii=False))

            def _ios(self, path):
                info = ios_package()
                host = self.headers.get("Host") or "%s:%s" % (mobile_local_ip(), srv.cfg["port"])
                base = "http://%s/ios/" % host
                nm = path[len("/ios"):].lstrip("/")
                if nm in ("", "index.html"):
                    return self._send(200, ios_page_html(info, base), "text/html; charset=utf-8")
                if nm == "icon.png":
                    return self._send(200, mobile_icon_png(), "image/png")
                if not info:
                    return self._send(404, json.dumps({"err": "keine iPhone-App im Programm"}), "application/json")
                if nm == "version.json":
                    return self._send(200, json.dumps(ios_version_json(info, base), ensure_ascii=False),
                                      "application/json; charset=utf-8", {"Cache-Control": "no-store"})
                if nm == "apps.json":
                    return self._send(200, json.dumps(ios_apps_json(info, base), ensure_ascii=False, indent=1),
                                      "application/json; charset=utf-8", {"Cache-Control": "no-store"})
                if nm == IOS_IPA:
                    try:
                        with open(info["path"], "rb") as fh:
                            data = fh.read()
                    except Exception as exc:
                        return self._send(500, str(exc), "text/plain")
                    print("[IOS] iPhone-App %s (Build %d) an %s" % (info["version"], info["build"], self.client_address[0]))
                    return self._send(200, data, "application/octet-stream",
                                      {"Content-Disposition": "attachment; filename=" + IOS_IPA})
                return self._send(404, "nicht gefunden", "text/plain")

            def do_GET(self):
                path = _up.urlsplit(self.path).path
                if path in ("/icon.png", "/apple-touch-icon.png", "/apple-touch-icon-precomposed.png"):
                    return self._send(200, mobile_icon_png(), "image/png")
                if not lic_ok():
                    return self._send(423, LIC_LOCKED_HTML, "text/html; charset=utf-8")
                if path == "/ios" or path.startswith("/ios/"):            # v1.20.0: iPhone-App-Updates
                    return self._ios(path)
                if not self._ok():
                    return self._send(403, MOBILE_DENIED_HTML, "text/html; charset=utf-8")
                srv.last_seen = time.time()
                srv.clients[self.client_address[0]] = time.time()
                if path in ("/", "/index.html"):
                    ck = "sck=%s; Path=/; Max-Age=315360000; SameSite=Lax" % srv.cfg["code"]
                    return self._send(200, mobile_html(srv.cfg["code"]), "text/html; charset=utf-8", {"Set-Cookie": ck})
                if path == "/manifest.json":
                    return self._send(200, json.dumps({
                        "name": "Studio Control", "short_name": "Studio", "display": "standalone",
                        "background_color": "#000000", "theme_color": "#000000",
                        "start_url": "/?k=" + srv.cfg["code"],
                        "icons": [{"src": "/icon.png", "sizes": "180x180", "type": "image/png"}]}),
                        "application/manifest+json")
                if path == "/api/state":
                    q = _up.parse_qs(_up.urlsplit(self.path).query)
                    page = (q.get("p") or ["ov"])[0]
                    unl = page != "dev" or srv.tok_ok((q.get("t") or [""])[0])
                    try:
                        return self._json(srv.call(lambda: srv.state(page, unl)))
                    except Exception as exc:
                        return self._json({"err": str(exc)}, 503)
                return self._send(404, "nicht gefunden", "text/plain; charset=utf-8")

            def do_POST(self):
                if not lic_ok():
                    return self._json({"err": "Am PC ist kein g\u00fcltiger Lizenzschl\u00fcssel eingetragen"}, 423)
                if not self._ok():
                    return self._json({"err": "kein Zugriff"}, 403)
                srv.last_seen = time.time()
                try:
                    n = int(self.headers.get("Content-Length") or 0)
                    data = json.loads(self.rfile.read(min(n, 200000)).decode("utf-8") or "{}")
                except Exception:
                    return self._json({"err": "ungueltige Anfrage"}, 400)
                path = _up.urlsplit(self.path).path
                try:
                    if path == "/api/act":
                        try:
                            r = srv.call(lambda: srv.mirror.act(str(data.get("id")), data.get("op"), data.get("v")), 2.5)
                        except TimeoutError:
                            r = "l\u00e4uft am PC ..."
                    elif path == "/api/unlock":                                 # v1.19.1
                        okp, pmsg = pin_check(str(data.get("pin") or ""))
                        if not okp:
                            return self._json({"r": pmsg})
                        return self._json({"r": "ok", "t": srv.tok_new()})
                    elif path == "/api/device":
                        if not srv.tok_ok(str(data.get("t") or "")):           # v1.19.1: Seite gesperrt
                            return self._json({"r": "Seite Ger\u00e4te gesperrt - PIN eingeben", "pin": False})
                        r = srv.call(lambda: "ok" if srv.app.set_device(str(data.get("key")), bool(data.get("on")),
                                                                          quiet=True) else "Fehler")
                    elif path == "/api/check":
                        r = srv.call(lambda: (srv.app.check_all(force=True), "ok")[1])
                    else:
                        return self._json({"err": "unbekannt"}, 404)
                    return self._json({"r": r})
                except Exception as exc:
                    return self._json({"err": str(exc)}, 503)

        class S(_ss.ThreadingMixIn, _hs.HTTPServer):
            daemon_threads = True
            allow_reuse_address = True

        try:
            self.httpd = S(("0.0.0.0", int(self.cfg["port"])), H)
        except Exception as exc:
            self.httpd = None
            self.err = "Port %s belegt oder gesperrt: %s" % (self.cfg["port"], exc)
            print("[HANDY] " + self.err)
            return False
        self.err = ""
        self.th = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.th.start()
        print("[HANDY] Handy-App bereit: %s" % self.url())
        return True

    def stop(self):
        h, self.httpd = self.httpd, None
        if h:
            try:
                h.shutdown()
                h.server_close()
            except Exception:
                pass

    def new_code(self):
        self.cfg["code"] = _secrets.token_urlsafe(9)
        mobile_save_cfg(self.cfg)

    # ---- Inhalt fuer das Handy (Tk-Thread)
    def state(self, page, unlocked=True):
        app = self.app
        pages = [{"k": "ov", "l": "Übersicht", "c": "#636366"}]
        for key in DEVICE_KEYS:
            mod = app._devmods.get(key)
            if mod is not None:
                lab = DEVICE_BY_KEY[key][2]
                info = app._tile_info.get(mod) or ("wait", "prüfe ...", "", "")
                pages.append({"k": key, "l": lab, "c": app._icon_col.get(lab, "#8e8e93"),
                              "s": info[0], "st": info[1], "sub": info[2], "ms": info[3]})
        out = {"app": APP_NAME, "ver": VERSION, "copy": COPYRIGHT, "pages": pages,
               "time": time.strftime("%H:%M:%S"), "page": page}
        if page == "dev" and not unlocked:
            out["locked"] = True
        elif page == "dev":
            out["devices"] = [{"k": k, "l": DEVICE_BY_KEY[k][2], "c": app._icon_col.get(DEVICE_BY_KEY[k][2], "#8e8e93"),
                               "sub": APPLE_TITLES.get(DEVICE_BY_KEY[k][1].__name__, ("", ""))[1],
                               "on": app._devmods.get(k) is not None} for k in DEVICE_KEYS]
        elif page in DEVICE_KEYS:
            mod = app._devmods.get(page)
            if mod is None:
                out["gone"] = True
            else:
                self.mirror.reg = {}
                out["secs"] = self.mirror.snapshot(mod)
                out["title"] = DEVICE_BY_KEY[page][2]
        return out


_MOBILE_ICON = [None]


def mobile_icon_png():
    """180x180 PNG (blau, drei Regler) ohne Fremdbibliothek."""
    if _MOBILE_ICON[0]:
        return _MOBILE_ICON[0]
    import zlib as _z
    W = 180
    rows = []
    for y in range(W):
        r = bytearray([0])
        for x in range(W):
            col = (10, 132, 255)
            for i, (cx, ky) in enumerate(((54, 112), (90, 65), (126, 94))):
                if abs(x - cx) <= 4 and 36 <= y <= 144:
                    col = (170, 210, 255)
                if abs(x - cx) <= 15 and abs(y - ky) <= 9:
                    col = (255, 255, 255)
            r += bytes(col)
        rows.append(bytes(r))
    raw = b"".join(rows)

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", _z.crc32(t + d) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)) \
        + chunk(b"IDAT", _z.compress(raw, 9)) + chunk(b"IEND", b"")
    _MOBILE_ICON[0] = png
    return png


MOBILE_DENIED_HTML = ("<!doctype html><meta name=viewport content='width=device-width'><body style='background:#000;"
                      "color:#fff;font-family:-apple-system,sans-serif;padding:24px'><h2>Studio Control</h2>"
                      "<p>Kein Zugriff. Bitte am PC unter <b>Handy-App</b> den QR-Code neu scannen.</p></body>")


def mobile_html(code):
    return MOBILE_APP_HTML.replace("__CODE__", code).replace("__VER__", VERSION)


MOBILE_APP_HTML = r"""<!doctype html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Studio">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.json">
<title>Studio Control</title>
<style>
:root{--bg:#000;--card:#1c1c1e;--card2:#2c2c2e;--sep:#38383a;--t:#fff;--t2:#8e8e93;--blue:#0a84ff;--green:#30d158;--red:#ff453a;--orange:#ff9f0a}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;background:var(--bg);color:var(--t);font:16px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header{position:sticky;top:0;z-index:5;background:rgba(0,0,0,.86);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);
 padding:calc(env(safe-area-inset-top) + 8px) 16px 8px;border-bottom:.5px solid var(--sep)}
.hrow{display:flex;align-items:center;gap:10px}
.brand{color:var(--blue);font-size:12px;font-weight:700;letter-spacing:1px}
h1{margin:2px 0 0;font-size:30px;font-weight:800;flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.back{color:var(--blue);font-size:17px;background:none;border:0;padding:4px 0;display:none}
.dot{width:10px;height:10px;border-radius:5px;background:var(--t2)}
main{padding:12px 12px calc(env(safe-area-inset-bottom) + 90px)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.tile{background:var(--card);border-radius:16px;padding:12px;min-height:104px;display:flex;flex-direction:column;gap:4px}
.tile .ic{width:30px;height:30px;border-radius:8px}
.tile b{font-size:16px}.tile small{color:var(--t2);font-size:12px;word-break:break-all}
.st{font-size:13px;font-weight:600}
.sum{color:var(--t2);font-size:13px;margin:2px 4px 10px}
.sec{margin:16px 0 0}.sec h3{color:var(--t2);font-size:13px;font-weight:600;text-transform:uppercase;margin:0 6px 6px;letter-spacing:.3px}
.card{background:var(--card);border-radius:14px;overflow:hidden}
.row{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:10px 12px;border-bottom:.5px solid var(--sep);min-height:44px}
.row:last-child{border-bottom:0}
.lab{flex:1 1 auto;min-width:40%;white-space:pre-wrap;word-break:break-word}
.lab.k{color:var(--t2);flex:0 0 auto;min-width:30%}
button.b{background:var(--card2);color:var(--blue);border:0;border-radius:10px;padding:9px 14px;font-size:15px;font-weight:600}
button.b.pri{background:var(--blue);color:#fff}
button.b[disabled]{opacity:.35}
.sw{position:relative;width:51px;height:31px;flex:0 0 51px;border-radius:16px;background:#39393d;transition:.2s}
.sw:after{content:"";position:absolute;top:2px;left:2px;width:27px;height:27px;border-radius:14px;background:#fff;transition:.2s}
.sw.on{background:var(--green)}.sw.on:after{left:22px}.sw.dis{opacity:.4}
.chk{display:flex;align-items:center;gap:10px;flex:1 1 100%;justify-content:space-between}
select,input[type=text]{background:var(--card2);color:var(--t);border:0;border-radius:9px;padding:9px 10px;font-size:16px;flex:1 1 140px;min-width:0}
input[type=range]{flex:1 1 160px}
table{border-collapse:collapse;width:100%;font-size:13px}td,th{padding:5px 6px;border-bottom:.5px solid var(--sep);text-align:left}
th{color:var(--t2);font-weight:600}.tw{overflow-x:auto;width:100%}
pre{margin:0;white-space:pre-wrap;font:12px ui-monospace,Menlo,monospace;color:#d1d1d6;max-height:260px;overflow:auto;width:100%}
nav{position:fixed;left:0;right:0;bottom:0;z-index:6;background:rgba(18,18,20,.92);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);
 border-top:.5px solid var(--sep);display:flex;overflow-x:auto;padding:6px 6px calc(env(safe-area-inset-bottom) + 6px);gap:4px}
nav a{flex:0 0 auto;color:var(--t2);text-decoration:none;font-size:11px;display:flex;flex-direction:column;align-items:center;gap:3px;padding:2px 8px;min-width:58px}
nav a i{width:24px;height:24px;border-radius:7px;display:block;opacity:.9}
nav a.on{color:var(--blue)}nav a.on i{box-shadow:0 0 0 2px var(--blue)}
.toast{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(env(safe-area-inset-bottom) + 86px);background:#2c2c2e;color:#fff;
 padding:10px 16px;border-radius:12px;font-size:14px;opacity:0;transition:.25s;z-index:9;max-width:90%}
.toast.v{opacity:1}
.hint{color:var(--t2);font-size:13px;padding:10px 6px;line-height:1.4}
.big{display:flex;gap:10px;margin:4px 0 12px}.big button{flex:1}
.copy{color:#5b6578;font-size:11px;text-align:center;margin-top:24px}
.pc{font-size:11px;color:var(--t2)}
</style></head><body>
<header><div class="brand">PFEIFFER AUDIO</div>
<div class="hrow"><button class="back" id="back">&lsaquo; Zur&uuml;ck</button><h1 id="ttl">Studio</h1><span class="dot" id="dot" title="Verbindung"></span></div></header>
<main id="m"></main><nav id="nav"></nav><div class="toast" id="toast"></div>
<script>
"use strict";
const K="__CODE__";let TOK="",PAGE=localStorage.getItem("scpage")||"ov",busy=0,timer=null,last=null,editing=false;
const $=i=>document.getElementById(i);
const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const SC={ok:"#30d158",part:"#ff9f0a",bad:"#ff453a",none:"#8e8e93",wait:"#8e8e93"};
function toast(t){const e=$("toast");e.textContent=t;e.classList.add("v");clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove("v"),2200)}
async function api(p,body){const o={headers:{"X-SC-Key":K}};if(body){o.method="POST";o.headers["Content-Type"]="application/json";o.body=JSON.stringify(body)}
 const r=await fetch(p+(p.includes("?")?"&":"?")+"k="+K,o);const j=await r.json().catch(()=>({err:"keine Antwort"}));if(!r.ok||j.err)throw new Error(j.err||("Fehler "+r.status));return j}
function go(p){if(p!="dev")TOK="";PAGE=p;localStorage.setItem("scpage",p);last=null;window.scrollTo(0,0);load()}
$("back").onclick=()=>go("ov");
async function load(){if(editing)return;try{const s=await api("/api/state?p="+encodeURIComponent(PAGE)+(PAGE=="dev"&&TOK?"&t="+TOK:""));$("dot").style.background="#30d158";render(s)}
 catch(e){$("dot").style.background="#ff453a";if(!last)$("m").innerHTML='<div class="hint">Keine Verbindung zum PC.<br>Studio Control App am PC gestartet und das Handy im selben WLAN?<br><br>'+esc(e.message)+'</div>'}
 clearTimeout(timer);timer=setTimeout(load,PAGE=="ov"?2500:1500)}
function nav(s){const n=$("nav");let h=a("ov","Übersicht","#636366");for(const p of s.pages.slice(1))h+=a(p.k,p.l,p.c);h+=a("dev","Geräte","#636366");
 n.innerHTML=h;function a(k,l,c){return '<a href="#" data-k="'+k+'" class="'+(PAGE==k?"on":"")+'"><i style="background:'+c+'"></i>'+esc(l)+'</a>'}
 n.querySelectorAll("a").forEach(x=>x.onclick=e=>{e.preventDefault();go(x.dataset.k)})}
function render(s){const sig=JSON.stringify(s);if(sig===last)return;last=sig;nav(s);
 const m=$("m");$("back").style.display=PAGE=="ov"?"none":"inline";
 if(PAGE=="ov"){$("ttl").textContent="Übersicht";let ok=0,kn=0;let h="";
  for(const p of s.pages.slice(1)){if(["ok","part","bad"].includes(p.s)){kn++;if(p.s=="ok")ok++}
   h+='<div class="tile" data-k="'+p.k+'"><i class="ic" style="background:'+p.c+'"></i><b>'+esc(p.l)+'</b><small>'+esc(p.sub)+'</small><span class="st" style="color:'+(SC[p.s]||"#8e8e93")+'">● '+esc(p.st)+'</span>'+(p.ms?'<small>'+esc(p.ms)+'</small>':'')+'</div>'}
  m.innerHTML='<div class="sum">'+(kn?ok+" von "+kn+" Geräten erreichbar":"prüfe Geräte ...")+' · Stand '+esc(s.time)+'</div>'
   +'<div class="big"><button class="b pri" id="chk">Jetzt prüfen</button></div>'
   +(s.pages.length>1?'<div class="grid">'+h+'</div>':'<div class="hint">Kein Gerät aktiv - unten auf „Geräte“ tippen.</div>')
   +'<div class="copy">'+esc(s.app)+' v'+esc(s.ver)+' · '+esc(s.copy)+'<br>Nutzung nur mit Lizenz</div>';
  m.querySelectorAll(".tile").forEach(t=>t.onclick=()=>go(t.dataset.k));
  $("chk").onclick=async()=>{try{await api("/api/check",{});toast("Prüfung läuft ...")}catch(e){toast(e.message)}};return}
 if(PAGE=="dev"&&s.locked){$("ttl").textContent="Geräte";TOK="";
  m.innerHTML='<div class="hint" style="text-align:center;font-size:40px">🔒</div><div class="hint" style="text-align:center"><b>Geräte - gesperrt</b><br>Diese Seite öffnet sich nur mit der 6-stelligen PIN.</div><div class="big" style="text-align:center"><input id="pin" type="password" inputmode="numeric" pattern="[0-9]*" maxlength="6" autocomplete="off" style="font-size:26px;width:9em;text-align:center;letter-spacing:6px"><br><br><button class="b pri" id="pok">Öffnen</button></div>';
  const go2=async()=>{const p=$("pin").value.trim();if(!/^[0-9]{6}$/.test(p)){toast("Genau 6 Ziffern eingeben");return}try{const r=await api("/api/unlock",{pin:p});if(r.r=="ok"){TOK=r.t;editing=false;last=null;load()}else{toast(r.r);$("pin").value=""}}catch(e){toast(e.message)}};
  $("pok").onclick=go2;$("pin").onkeydown=e=>{if(e.key=="Enter")go2()};$("pin").onfocus=()=>editing=true;$("pin").onblur=()=>editing=false;setTimeout(()=>{try{$("pin").focus()}catch(e){}},100);return}
 if(PAGE=="dev"){$("ttl").textContent="Geräte";let h='<div class="hint">Entsperrt. Wie am PC: deaktiviert = Seite weg, keine Verbindung, Einstellungen bleiben.</div><div class="big"><button class="b" id="plock">🔒 Sperren</button></div><div class="card">';
  for(const d of s.devices)h+='<div class="row"><i class="ic" style="width:28px;height:28px;border-radius:7px;background:'+d.c+'"></i><span class="lab"><b>'+esc(d.l)+'</b><br><span class="pc">'+esc(d.sub)+'</span></span><span class="sw'+(d.on?" on":"")+'" data-k="'+d.k+'"></span></div>';
  m.innerHTML=h+'</div>';$("plock").onclick=()=>{TOK="";go("ov")};
  m.querySelectorAll(".sw").forEach(x=>x.onclick=async()=>{x.classList.toggle("on");try{const r=await api("/api/device",{key:x.dataset.k,on:x.classList.contains("on"),t:TOK});if(r.r!="ok"){toast(r.r);if(r.pin===false)TOK=""}}catch(e){toast(e.message)}last=null;load()});return}
 if(s.gone){m.innerHTML='<div class="hint">Dieses Gerät ist am PC deaktiviert.</div>';$("ttl").textContent="";return}
 $("ttl").textContent=s.title||"";let h="";
 for(const sec of s.secs){h+='<div class="sec">'+(sec.title?'<h3>'+esc(sec.title)+'</h3>':'')+'<div class="card">';
  for(const row of sec.rows){h+='<div class="row">';const two=row.length==2&&row[0].t=="label"&&row[1].t=="label";
   row.forEach((it,i)=>h+=item(it,two&&i==0));h+='</div>'}h+='</div></div>'}
 m.innerHTML=h+'<div class="copy">'+esc(s.copy)+'</div>';bind(m)}
function item(it,key){const c=it.c&&!/^#(fff|ffffff|f2f2f7)$/i.test(it.c)?' style="color:'+it.c+'"':"";
 switch(it.t){
 case "label":return '<span class="lab'+(key?" k":"")+'"'+c+'>'+esc(it.text)+'</span>';
 case "button":return '<button class="b" data-id="'+esc(it.id)+'"'+(it.off?" disabled":"")+'>'+esc(it.text)+'</button>'+(it.pc?'<span class="pc">am PC</span>':'');
 case "check":return '<span class="chk"><span>'+esc(it.text)+'</span><span class="sw'+(it.on?" on":"")+(it.off?" dis":"")+'" data-id="'+esc(it.id)+'"></span></span>';
 case "relay":return '<span class="chk"><span>'+esc(it.text)+'</span><span class="sw'+(it.on?" on":"")+'" data-id="'+esc(it.id)+'"></span></span>';
 case "combo":return '<select data-id="'+esc(it.id)+'"'+(it.off?" disabled":"")+'>'+(it.vals.includes(it.val)?"":'<option>'+esc(it.val)+'</option>')+it.vals.map(v=>'<option'+(v==it.val?" selected":"")+'>'+esc(v)+'</option>').join("")+'</select>';
 case "entry":return '<input type="text" data-id="'+esc(it.id)+'" value="'+esc(it.val)+'"'+(it.off?" readonly":"")+' autocapitalize="off" autocorrect="off">';
 case "scale":return '<input type="range" data-id="'+esc(it.id)+'" min="'+it.min+'" max="'+it.max+'" step="any" value="'+it.val+'"'+(it.off?" disabled":"")+'>';
 case "table":return '<div class="tw"><table><tr>'+it.head.map(x=>'<th>'+esc(x)+'</th>').join("")+'</tr>'+it.rows.map(r=>'<tr>'+r.map(x=>'<td>'+esc(x)+'</td>').join("")+'</tr>').join("")+'</table></div>';
 case "text":return '<pre>'+esc(it.text)+'</pre>';}return ""}
async function act(id,v){try{const r=await api("/api/act",{id:id,v:v});if(r.r&&r.r!="ok")toast(r.r)}catch(e){toast(e.message)}last=null;setTimeout(load,350)}
function bind(m){m.querySelectorAll("button.b[data-id]").forEach(b=>b.onclick=()=>{b.disabled=true;act(b.dataset.id)});
 m.querySelectorAll(".sw[data-id]").forEach(x=>x.onclick=()=>{if(x.classList.contains("dis"))return;x.classList.toggle("on");act(x.dataset.id)});
 m.querySelectorAll("select[data-id]").forEach(x=>x.onchange=()=>act(x.dataset.id,x.value));
 m.querySelectorAll("input[type=range]").forEach(x=>x.onchange=()=>act(x.dataset.id,x.value));
 m.querySelectorAll("input[type=text]").forEach(x=>{x.onfocus=()=>editing=true;x.onblur=()=>{editing=false;if(x.value!=x.defaultValue)act(x.dataset.id,x.value)};x.onkeydown=e=>{if(e.key=="Enter")x.blur()}})}
document.addEventListener("visibilitychange",()=>{if(!document.hidden){last=null;load()}});
load();
</script></body></html>"""


class MobilePage(tk.Frame):
    """Seite 'Handy-App': Server, QR-Code, Adresse, Zugriffscode."""

    def __init__(self, parent, app):
        A = APPLE
        super().__init__(parent, bg=A["bg"])
        self.app = app
        F = A.get("font", "Segoe UI")
        hdr = tk.Frame(self, bg=A["bg"])
        hdr.pack(fill="x")
        tk.Label(hdr, text="Handy-App", bg=A["bg"], fg="#FFFFFF", font=(F, 22, "bold")).pack(
            side="left", padx=(14, 10), pady=(10, 4))
        tk.Label(hdr, text="iPhone / iPad / Android im selben WLAN", bg=A["bg"], fg=A["label2"],
                 font=(F, 10)).pack(side="left", pady=(18, 4))
        self.body = ttk.Frame(self)
        self.body.pack(fill="both", expand=True, padx=8, pady=4)
        self.refresh()

    def refresh(self):
        for w in self.body.winfo_children():
            w.destroy()
        srv = self.app.mobile
        b = self.body
        A = APPLE
        F = A.get("font", "Segoe UI")
        lf = ttk.LabelFrame(b, text="Verbinden")
        lf.pack(fill="x", padx=6, pady=6)
        run = srv.running()
        left = ttk.Frame(lf)
        left.grid(row=0, column=0, sticky="nw", padx=8, pady=8)
        ttk.Label(left, text=("●  bereit" if run else ("●  aus" + ("  -  " + srv.err if srv.err else ""))),
                  foreground=A["green"] if run else A["red"], font=(F, 11, "bold"),
                  wraplength=360, justify="left").pack(anchor="w", pady=(0, 6))
        for t in ("1.  Handy ins selbe WLAN wie dieser PC.",
                  "2.  QR-Code mit der Kamera scannen.",
                  "3.  iPhone: in Safari Teilen > „Zum Home-Bildschirm“.",
                  "     Android: Menü > „Zum Startbildschirm hinzufügen“.",
                  "4.  Fertig - die App läuft nicht ab und zeigt immer",
                  "     denselben Stand wie dieses Programm."):
            ttk.Label(left, text=t).pack(anchor="w")
        ttk.Label(left, text="Adresse", foreground=A["label2"]).pack(anchor="w", pady=(10, 0))
        ent = ttk.Entry(left, width=44)
        ent.insert(0, srv.url())
        ent.configure(state="readonly")
        ent.pack(anchor="w", fill="x")
        bar = ttk.Frame(left)
        bar.pack(anchor="w", pady=(8, 0))
        ttk.Button(bar, text="Stoppen" if run else "Starten", style="Accent.TButton",
                   command=self.toggle).pack(side="left", padx=(0, 6))
        ttk.Button(bar, text="Im Browser am PC testen", command=self.test).pack(side="left", padx=(0, 6))
        ttk.Button(bar, text="Neuer Zugriffscode", command=self.new_code).pack(side="left")
        self.v_auto = tk.BooleanVar(value=bool(srv.cfg.get("auto", True)))
        ttk.Checkbutton(left, text="Beim Programmstart automatisch bereitstellen", variable=self.v_auto,
                        command=self.save_auto).pack(anchor="w", pady=(8, 0))
        cv = tk.Canvas(lf, width=232, height=232, bg="#FFFFFF", highlightthickness=0)
        cv.grid(row=0, column=1, sticky="ne", padx=12, pady=10)
        self.draw_qr(cv, srv.url())
        lf.grid_columnconfigure(0, weight=1)
        # v1.20.0: iPhone-App ueber das Netzwerk aktualisieren
        inf = ios_package()
        ifr = ttk.LabelFrame(b, text="iPhone-App (Studio Control iOS) - Updates \u00fcber das Netzwerk")
        ifr.pack(fill="x", padx=6, pady=6)
        ttk.Label(ifr, text=("\u25cf  iPhone-App %s (Build %d) wird im WLAN bereitgestellt" % (inf["version"], inf["build"]))
                  if inf and run else ("\u25cf  keine iPhone-App im Programm" if not inf else
                                       "\u25cf  Handy-Schnittstelle aus - erst Starten"),
                  foreground=A["green"] if (inf and run) else A["orange"] if inf else A["red"],
                  font=(F, 11, "bold")).pack(anchor="w", padx=8, pady=(8, 2))
        ttk.Label(ifr, text="Die iPhone-App (ab 1.5.0) findet diesen PC selbst und holt ihre Updates von hier: "
                  "Info & Update > Nach Update suchen > Mit SideStore installieren. Mit jedem Update dieses "
                  "Programms kommt die passende iPhone-App mit.", wraplength=640, justify="left").pack(anchor="w", padx=8)
        ue = ttk.Entry(ifr, width=44)
        ue.insert(0, "http://%s:%s/ios/" % (mobile_local_ip(), srv.cfg["port"]))
        ue.configure(state="readonly")
        ue.pack(anchor="w", padx=8, pady=(6, 0))
        ib = ttk.Frame(ifr)
        ib.pack(anchor="w", padx=8, pady=(8, 10))
        ttk.Button(ib, text="Neueste iPhone-App von GitHub holen", command=self.ios_github).pack(side="left", padx=(0, 6))
        ttk.Button(ib, text="iPhone-App-Datei w\u00e4hlen ...", command=self.ios_file).pack(side="left", padx=(0, 6))
        ttk.Button(ib, text="Seite im Browser", command=lambda: webbrowser.open(
            "http://127.0.0.1:%s/ios/" % srv.cfg["port"])).pack(side="left")
        nf = ttk.LabelFrame(b, text="Gut zu wissen")
        nf.pack(fill="x", padx=6, pady=6)
        for t in ("Die Handy-App steckt im Programm - es gibt nichts zu installieren und nichts, was nach 7 Tagen abläuft.",
                  "Alles läuft über dieses Programm: dieselben Geräte, Einstellungen und Verbindungen. "
                  "Was am Handy geschaltet wird, steht sofort hier - und umgekehrt.",
                  "Jede Geräteseite wird von hier gespiegelt. Neue Funktionen kommen mit dem Update am PC "
                  "automatisch aufs Handy.",
                  "Knöpfe mit „...“ öffnen ein Fenster am PC und sind am Handy gesperrt. "
                  "Kennwörter werden nie ans Handy geschickt.",
                  "Der Link enthält den Zugriffscode. „Neuer Zugriffscode“ sperrt alle bisher verbundenen Handys aus.",
                  "Fragt Windows nach dem Netzwerkzugriff: für private Netzwerke zulassen (Port %d)." % srv.cfg["port"]):
            ttk.Label(nf, text="•  " + t, wraplength=640, justify="left").pack(anchor="w", padx=8, pady=2)

    def ios_github(self):
        self.app.toast("Hole die iPhone-App von GitHub ...")

        def work():
            ok, msg = ios_fetch_github()
            self.after(0, lambda: (self.app.toast(msg, "ok" if ok else "bad"), self.refresh()))
        threading.Thread(target=work, daemon=True).start()

    def ios_file(self):
        p = filedialog.askopenfilename(title="iPhone-App w\u00e4hlen", filetypes=[("iPhone-App", "*.ipa")])
        if not p:
            return
        ok, msg = ios_import_file(p)
        self.app.toast(msg, "ok" if ok else "bad")
        self.refresh()

    def draw_qr(self, cv, text):
        try:
            import qrcode
            q = qrcode.QRCode(border=2, error_correction=qrcode.constants.ERROR_CORRECT_M)
            q.add_data(text)
            q.make(fit=True)
            m = q.get_matrix()
        except Exception:
            cv.create_text(116, 116, text="QR-Code nicht verfügbar\n(Bibliothek qrcode fehlt)\n\nAdresse links\nim Safari eintippen",
                           fill="#000000", justify="center")
            return
        n = len(m)
        s = 232.0 / n
        for y, row in enumerate(m):
            for x, v in enumerate(row):
                if v:
                    cv.create_rectangle(x * s, y * s, (x + 1) * s + 0.6, (y + 1) * s + 0.6, fill="#000000", width=0)

    def toggle(self):
        srv = self.app.mobile
        if srv.running():
            srv.stop()
            self.app.toast("Handy-App gestoppt.")
        else:
            if srv.start():
                self.app.toast("Handy-App bereit.", "ok")
            else:
                self.app.toast(srv.err, "bad")
        self.refresh()

    def test(self):
        srv = self.app.mobile
        if not srv.running():
            srv.start()
        try:
            webbrowser.open(srv.url().replace(mobile_local_ip(), "127.0.0.1"))
        except Exception:
            pass
        self.refresh()

    def new_code(self):
        try:
            if not messagebox.askyesno("Neuer Zugriffscode", "Alle bisher verbundenen Handys verlieren den Zugriff "
                                       "und müssen den QR-Code neu scannen. Weiter?"):
                return
        except Exception:
            pass
        self.app.mobile.new_code()
        self.refresh()
        self.app.toast("Neuer Zugriffscode - QR-Code am Handy neu scannen.")

    def save_auto(self):
        self.app.mobile.cfg["auto"] = bool(self.v_auto.get())
        mobile_save_cfg(self.app.mobile.cfg)


class StudioApp(tk.Tk):
    def __init__(self):
        super().__init__()
        # v1.15.0: Hauptfenster erst zeigen, wenn es fertig ist - vorher Startbild
        self._splash = None
        self._splash_t0 = time.time()
        self._want_zoom = False
        try:
            self.withdraw()
            self._splash = show_start_splash(self)
        except Exception as exc:
            print("[START] Startbild nicht moeglich: %s" % exc)
            self._splash = None
        self.title("%s  v%s  -  T. Pfeiffer" % (APP_NAME, VERSION))
        # v1.7.9: Fenstergroesse an den Bildschirm anpassen (auch bei
        # Windows-Skalierung 125/150 %), Inhalte scrollen bei Bedarf.
        try:
            sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        except Exception:
            sw, sh = 1280, 1024
        w = max(640, min(1000, sw - 40))
        h = max(480, min(820, sh - 90))
        self.geometry("%dx%d+%d+%d" % (w, h, max(0, (sw - w) // 2), max(0, (sh - h) // 3)))
        self.minsize(min(w, 700), min(h, 480))
        if sw < 1040 or sh < 900:
            self._want_zoom = True        # v1.15.0: erst nach dem Startbild
        # Globales dunkles Touchpanel-Design aktivieren (ttk + tk)
        try:
            apply_touch_theme(self)
        except Exception:
            try:
                ttk.Style().theme_use("clam")
            except Exception:
                pass

        # Senkrechte Layer-Bank links (Tabs von oben nach unten)
        self.main_nb = ttk.Notebook(self, style="Left.TNotebook")
        self.main_nb.pack(fill="both", expand=True)

        _STUDIO[0] = self
        self._tile_info = {}               # v1.17.0: Stand je Geraet fuer die Handy-App
        self._pump_ui()
        self.toastbar = ToastBar(self)

        # v1.11.0: Startseite "Uebersicht"
        ov_outer = tk.Frame(self.main_nb, bg=APPLE["bg"])
        ov_pg = ScrollPage(ov_outer)
        ov_pg.pack(side="top", fill="both", expand=True)
        self.overview = OverviewPage(ov_pg.inner, self)
        self.overview.pack(fill="both", expand=True)

        def _page(cls, scroll=True, max_w=LAYOUT_MAX_W):
            # v1.7.9: jeder Layer sitzt in einer ScrollPage und wird angepasst
            # v1.9.1: darueber ein iOS-Grosstitel
            # v1.11.0: im Titel Statuspille + "Neu laden"
            outer = tk.Frame(self.main_nb, bg=APPLE["bg"])
            hdr = apple_large_title(outer, cls.__name__)
            hdr.pack(side="top", fill="x")
            F = APPLE.get("font", "Segoe UI")
            reload_lbl = tk.Label(hdr, text="\u21bb  Neu laden", bg=APPLE["bg"], fg=APPLE["blue"],
                                  font=(F, 10), cursor="hand2")
            pill = tk.Label(hdr, text="", bg=APPLE["bg"], fg=APPLE["label2"], font=(F, 10, "bold"))
            if not scroll:
                m = cls(outer)
                m.pack(side="top", fill="both", expand=True)
                m._page = outer
                m._pill = pill
                if callable(getattr(m, "addr_reload", None)):
                    reload_lbl.pack(side="right", padx=(6, 16), pady=(18, 4))
                    reload_lbl.bind("<Button-1>", lambda e, mm=m: self.reload_module(mm))
                pill.pack(side="right", padx=6, pady=(18, 4))
                try:
                    fit_layout(m, max_w)
                except Exception as exc:
                    print("[LAYOUT] %s: %s" % (cls.__name__, exc))
                return m
            pg = ScrollPage(outer)
            pg.pack(side="top", fill="both", expand=True)
            m = cls(pg.inner)
            m.pack(fill="both", expand=True)
            m._page = outer
            m._pill = pill
            if callable(getattr(m, "addr_reload", None)):
                reload_lbl.pack(side="right", padx=(6, 16), pady=(18, 4))
                reload_lbl.bind("<Button-1>", lambda e, mm=m: self.reload_module(mm))
            pill.pack(side="right", padx=6, pady=(18, 4))
            try:
                fit_layout(m, max_w)
            except Exception as exc:
                print("[LAYOUT] %s: %s" % (cls.__name__, exc))
            return m

        self._page_factory = _page

        # Reihenfolge der Seitenleiste: DEVICE_DEFS
        ICON_COL = {"Switch": APPLE["blue"], "Fritz!Box": APPLE["red"], "Speedport": APPLE["pink"],
                    "ClickShare": APPLE["teal"], "Mics": APPLE["orange"], "Beamer": APPLE["purple"],
                    "Drucker": APPLE["gray"], "Touchpanel": APPLE["indigo"],
                    "Steckdosen": APPLE["green"],
                    "Speedtest": "#32ADE6"}
        self._icon_col = ICON_COL
        try:
            ov_ico = apple_icon("#636366", 24, glyph="Uebersicht")
            self.main_nb.add(ov_outer, text=self._tab_label("\u00dcbersicht"), image=ov_ico, compound="left")
        except Exception:
            self.main_nb.add(ov_outer, text=self._tab_label("\u00dcbersicht"))
        self._ov_page = ov_outer

        # v1.14.0: nur aktive Geraete laden
        self._dev_cfg = dev_load_config()
        pin_import_new()                              # v1.19.0: PIN aus dem Setup
        self._devmods = {}
        self._modules = []
        self._cur_mod = None
        for key in DEVICE_KEYS:
            self._devmods[key] = None
            setattr(self, key, None)
        for key in DEVICE_KEYS:
            if self._dev_cfg.get(key, True):
                try:
                    self._create_device(key)
                except Exception as exc:
                    print("[GERAETE] %s konnte nicht geladen werden: %s" % (key, exc))
        print("[GERAETE] aktiv: %s" % (", ".join(k for k in DEVICE_KEYS if self._devmods.get(k)) or "keins"))

        # v1.14.0: Seite "Geraete" vor "Info & Update"
        dv_outer = tk.Frame(self.main_nb, bg=APPLE["bg"])
        dv_pg = ScrollPage(dv_outer)
        dv_pg.pack(side="top", fill="both", expand=True)
        self.devices_page = DevicesPage(dv_pg.inner, self)
        self.devices_page.pack(fill="both", expand=True)
        self._dev_page = dv_outer
        try:
            self.main_nb.add(dv_outer, text=self._tab_label("Ger\u00e4te"),
                             image=apple_icon("#636366", 24, glyph="Geraete"), compound="left")
        except Exception:
            self.main_nb.add(dv_outer, text=self._tab_label("Ger\u00e4te"))

        # v1.17.0: Seite "Handy-App" (Server im Programm)
        self.mobile = MobileServer(self)
        mb_outer = tk.Frame(self.main_nb, bg=APPLE["bg"])
        mb_pg = ScrollPage(mb_outer)
        mb_pg.pack(side="top", fill="both", expand=True)
        if self.mobile.cfg.get("auto", True):
            self.mobile.start()
        self.mobile_page = MobilePage(mb_pg.inner, self)
        self.mobile_page.pack(fill="both", expand=True)
        self._mob_page = mb_outer
        try:
            self.main_nb.add(mb_outer, text=self._tab_label("Handy-App"),
                             image=apple_icon("#636366", 24, glyph="Handy"), compound="left")
        except Exception:
            self.main_nb.add(mb_outer, text=self._tab_label("Handy-App"))

        # v1.12.0: Seite "Info & Update" am Ende der Seitenleiste
        up_outer = tk.Frame(self.main_nb, bg=APPLE["bg"])
        up_pg = ScrollPage(up_outer)
        up_pg.pack(side="top", fill="both", expand=True)
        self.update_page = UpdatePage(up_pg.inner, self)
        self.update_page.pack(fill="both", expand=True)
        self._up_page = up_outer
        try:
            self.main_nb.add(up_outer, text=self._tab_label("Info & Update"),
                             image=apple_icon("#636366", 24, glyph="Update"), compound="left")
        except Exception:
            self.main_nb.add(up_outer, text=self._tab_label("Info & Update"))
        self.pin_gate_setup()                           # v1.20.0: Geraete, Handy-App, Info & Update nur mit PIN

        # Alle Eingaben sichern: bei jedem Reiterwechsel und beim Schliessen.
        # v1.10.1: nur den verlassenen Layer sichern (vorher alle 11 Dateien je Klick)

        def _tab_changed(_e=None):
            prev = self._cur_mod
            if prev is not None and prev in self._modules:
                fn = getattr(prev, "save_state", None)
                if callable(fn):
                    try:
                        fn()
                    except Exception:
                        pass
            try:
                sel = self.main_nb.select()
                self._cur_mod = next((m for m in self._modules if str(m._page) == sel), None)
            except Exception:
                sel = ""
                self._cur_mod = None
            # v1.20.0: Geraete, Handy-App, Info & Update nur mit PIN; beim Verlassen wieder sperren
            try:
                if sel in self._pin_covers:
                    if not self._pin_open:
                        self.after(60, self.pin_gate_ask)
                elif self._pin_open:
                    self.pin_gate_lock()
            except Exception:
                pass
        self.main_nb.bind("<<NotebookTabChanged>>", _tab_changed)
        apple_dark_titlebar(self)
        # v1.11.0: Tastatur + Erreichbarkeit
        self.bind_all("<F5>", lambda e: self.reload_module(self._cur_mod))
        self.bind_all("<F1>", open_handbook)            # v1.16.0
        self.bind_all("<Control-Key-0>", lambda e: self.main_nb.select(self._ov_page))
        for n in range(1, 10):
            self.bind_all("<Control-Key-%d>" % n,
                          lambda e, k=n: self.show(self._modules[k - 1]) if k <= len(self._modules) else None)
        self.after(700, self.check_all)
        # v1.12.0: Start als gelungen melden (Starter), Hinweise, Update-Suche
        self.after(2500, mark_start_ok)
        self.after(3000, self._startup_update_info)
        self.after(5000, lambda: lic_tick(self))       # v1.18.0: Lizenz stuendlich nachpruefen
        # iOS-Grosstitel ueber der Seitenleiste
        try:
            tk.Label(self, text="Studio", bg=APPLE["bg"], fg="#FFFFFF",
                     font=(APPLE.get("font", "Segoe UI"), 22, "bold")).place(x=16, y=10)
        except Exception:
            pass
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        # v1.15.0: Startbild mindestens SPLASH_MIN_S zeigen, dann das Programm
        rest = SPLASH_MIN_S - (time.time() - self._splash_t0)
        self.after(max(10, int(rest * 1000)) if self._splash is not None else 10, self._end_splash)

    def _end_splash(self):
        sp, self._splash = self._splash, None
        try:
            self.deiconify()
            if self._want_zoom:
                try:
                    self.state("zoomed")
                except Exception:
                    pass
            self.lift()
            self.focus_force()
        except Exception:
            pass
        if sp is not None:
            try:
                sp.destroy()
            except Exception:
                pass
        try:
            apple_dark_titlebar(self)
        except Exception:
            pass

    # ---- v1.14.0: Geraete laden / entladen ----
    @staticmethod
    def _tab_label(s):
        # v1.9.0: Proportionalschrift, Breite ueber den Reiter-Stil (width)
        return "  " + s

    def _create_device(self, key):
        """Modul erzeugen und an seiner festen Position einhaengen."""
        _k, cls, label, opts, _eff = DEVICE_BY_KEY[key]
        mod = self._page_factory(cls, **opts)
        before = [k for k in DEVICE_KEYS[:DEVICE_KEYS.index(key)] if self._devmods.get(k) is not None]
        pos = 1 + len(before)                      # Reiter 0 = Uebersicht
        try:
            if pos >= self.main_nb.index("end"):
                pos = "end"
        except Exception:
            pos = "end"
        col = self._icon_col.get(label, APPLE["gray"])
        try:
            ico = apple_icon(col, 24, glyph=label)
            self.main_nb.insert(pos, mod._page, text=self._tab_label(label), image=ico, compound="left")
        except Exception:
            self.main_nb.insert(pos, mod._page, text=self._tab_label(label))
        mod._label = label
        mod._chk_busy = False
        mod._dev_key = key
        self.overview.add(mod, label, col, index=len(before))
        self._devmods[key] = mod
        setattr(self, key, mod)
        self._modules = [self._devmods[k] for k in DEVICE_KEYS if self._devmods.get(k) is not None]
        return mod

    def _stop_module(self, mod):
        """Eingaben sichern, Verbindungen/Threads/Zeitgeber beenden."""
        fn = getattr(mod, "shutdown", None)
        if callable(fn):
            try:
                fn()
            except Exception:
                pass
        else:
            fn = getattr(mod, "save_state", None)
            if callable(fn):
                try:
                    fn()
                except Exception:
                    pass
        for a in ("_auto_after", "_auto_job"):
            j = getattr(mod, a, None)
            if j:
                try:
                    mod.after_cancel(j)
                except Exception:
                    pass
        cl = getattr(mod, "client", None)
        if cl is not None:
            try:
                cl.auto_reconnect = False
            except Exception:
                pass
            try:
                cl.disconnect()
            except Exception:
                pass
            try:
                cl._stop = True
            except Exception:
                pass

    def _remove_device(self, key):
        mod = self._devmods.get(key)
        if mod is None:
            return
        self._devmods[key] = None
        setattr(self, key, None)
        self._modules = [self._devmods[k] for k in DEVICE_KEYS if self._devmods.get(k) is not None]
        self._tile_info.pop(mod, None)
        if self._cur_mod is mod:
            self._cur_mod = None
        self._stop_module(mod)
        self.overview.remove(mod)
        try:
            self.main_nb.forget(mod._page)
        except Exception:
            pass
        try:
            mod._page.destroy()
        except Exception:
            pass

    # ---- v1.20.0: PIN-Tor fuer Geraete, Handy-App, Info & Update ----
    def pin_gate_setup(self):
        self._pin_open = False
        self._pin_asking = False
        self._pin_covers = {}
        A = APPLE
        F = A.get("font", "Segoe UI")
        for outer, title in ((self._dev_page, "Ger\u00e4te"), (self._mob_page, "Handy-App"),
                             (self._up_page, "Info & Update")):
            cv = tk.Frame(outer, bg=A["bg"])
            box = tk.Frame(cv, bg=A["bg"])
            box.place(relx=0.5, rely=0.38, anchor="center")
            tk.Label(box, text="\U0001F512", bg=A["bg"], fg="#FFFFFF", font=(F, 40)).pack()
            tk.Label(box, text="%s - gesperrt" % title, bg=A["bg"], fg="#FFFFFF", font=(F, 18, "bold")).pack(pady=(6, 2))
            tk.Label(box, text="Diese Seite \u00f6ffnet sich nur mit der 6-stelligen PIN.", bg=A["bg"], fg=A["label2"],
                     font=(F, 10)).pack(pady=(0, 12))
            ttk.Button(box, text="PIN eingeben", style="Accent.TButton", command=self.pin_gate_ask).pack()
            cv.place(relx=0, rely=0, relwidth=1, relheight=1)
            cv.lift()
            self._pin_covers[str(outer)] = cv

    def _pin_leave(self):
        try:
            self.main_nb.select(self._ov_page)
        except Exception:
            pass

    def pin_gate_ask(self):
        """PIN fragen; richtig = alle drei Seiten offen, bis eine andere Seite gewaehlt wird."""
        if self._pin_open or self._pin_asking:
            return
        try:
            if self.main_nb.select() not in self._pin_covers:
                return
        except Exception:
            return
        self._pin_asking = True
        try:
            if not pin_is_set():
                p = pin_dialog(self, "PIN festlegen", "Es ist noch keine PIN festgelegt. Bitte jetzt eine 6-stellige "
                               "PIN festlegen - danach \u00f6ffnen sich die Seiten Ger\u00e4te, Handy-App und "
                               "Info & Update nur noch mit dieser PIN.", confirm=True)
                if not p:
                    self._pin_leave()
                    return
                try:
                    pin_set(p)
                    self.toast("PIN festgelegt.", "ok")
                except Exception as exc:
                    self.toast("PIN nicht gespeichert: %s" % _short(exc), "bad")
                    self._pin_leave()
                    return
            else:
                p = pin_dialog(self, "PIN eingeben", "Die Seiten Ger\u00e4te, Handy-App und Info & Update sind mit "
                               "einer PIN gesch\u00fctzt.")
                if p is None:
                    self._pin_leave()
                    return
                ok, msg = pin_check(p)
                if not ok:
                    self.toast(msg, "bad")
                    self._pin_leave()
                    return
            self._pin_open = True
            for cv in self._pin_covers.values():
                cv.place_forget()
            try:
                self.devices_page.is_open = True
                self.devices_page.refresh()
                self.devices_page._lock_tick()
            except Exception:
                pass
        finally:
            self._pin_asking = False

    def pin_gate_lock(self):
        self._pin_open = False
        for cv in self._pin_covers.values():
            try:
                cv.place(relx=0, rely=0, relwidth=1, relheight=1)
                cv.lift()
            except Exception:
                pass
        try:
            self.devices_page.is_open = False
            self.devices_page._lock_tick()
        except Exception:
            pass

    def set_device(self, key, on, quiet=False):
        """Geraet aktivieren/deaktivieren (sofort) und Auswahl speichern."""
        label = DEVICE_BY_KEY[key][2]
        active = self._devmods.get(key) is not None
        if on != active:
            try:
                if on:
                    mod = self._create_device(key)
                    self.after(300, lambda m=mod: self.check_module(m))
                else:
                    self._remove_device(key)
            except Exception as exc:
                self.toast("%s: %s nicht m\u00f6glich - %s" % (label, "Aktivieren" if on else "Deaktivieren",
                                                             _short(exc)), "bad")
                print("[GERAETE] %s: %s" % (key, exc))
                return False
            print("[GERAETE] %s %s" % (key, "aktiviert" if on else "deaktiviert"))
            if not quiet:
                if on:
                    self.toast("%s aktiviert." % label, "ok")
                else:
                    self.toast("%s deaktiviert - %s." % (label, DEVICE_BY_KEY[key][4]))
        self._dev_cfg[key] = bool(on)
        dev_save_config(self._dev_cfg)
        return True

    # ---- v1.11.0: Hintergrund-Ergebnisse, Toasts, Erreichbarkeit ----
    def _pump_ui(self):
        for _i in range(200):
            try:
                cb, res, err = _UIQ.get_nowait()
            except queue.Empty:
                break
            try:
                cb(res, err)
            except Exception as exc:
                print("[UI] %s" % exc)
        self.after(50, self._pump_ui)

    def _startup_update_info(self):
        try:
            hin = update_info().get("hinweis")
            if hin and hin.get("text"):
                self.toast(hin["text"], "warn")
        except Exception:
            pass
        self.update_page.scan(quiet=True)

    def set_update_badge(self, on):
        try:
            self.main_nb.tab(self._up_page, image=apple_icon_badge(
                "#636366", 24, "Update", APPLE["green"] if on else None))
        except Exception:
            pass

    def restart(self):
        self.save_all()
        try:
            self.mobile.stop()
        except Exception:
            pass
        for m in list(self._modules):
            fn = getattr(m, "shutdown", None)
            if callable(fn):
                try:
                    fn()
                except Exception:
                    pass
        try:
            spawn_restart()
        except Exception as exc:
            messagebox.showerror(APP_NAME, "Neustart nicht m\u00f6glich: %s\n\nBitte das Programm von Hand "
                                 "neu starten." % _short(exc))
            return
        try:
            self.destroy()
        finally:
            os._exit(0)

    def toast(self, text, kind="info"):
        self.toastbar.show(text, kind)

    def show(self, mod):
        try:
            self.main_nb.select(mod._page)
        except Exception:
            pass

    def reload_module(self, mod):
        if mod is not None and mod not in self._modules:
            return
        fn = getattr(mod, "addr_reload", None)
        if callable(fn):
            try:
                fn()
            except Exception as exc:
                self.toast("%s: %s" % (getattr(mod, "_label", ""), _short(exc)), "bad")
        elif mod is None:
            self.check_all(force=True)

    def check_all(self, force=False):
        for mod in self._modules:
            self.check_module(mod)
        if force:
            self.toast("Pr\u00fcfe alle Ger\u00e4te ...")
        try:
            if self._chk_job is not None:
                self.after_cancel(self._chk_job)
        except AttributeError:
            pass
        self._chk_job = self.after(20000, self.check_all)

    def check_module(self, mod):
        if mod is None or mod not in self._modules:     # v1.14.0: deaktiviert
            return
        fn = getattr(mod, "status_targets", None)
        if not callable(fn) or getattr(mod, "_chk_busy", False):
            return
        try:
            targets = [(addr_clean(h), p) for (h, p) in fn() if h]
        except Exception:
            targets = []
        bad = [h for (h, _p) in targets if not addr_valid(h)]
        if bad:
            self._set_status(mod, "bad", "Adresse ung\u00fcltig", bad[0], "")
            return
        if not targets:
            self._set_status(mod, "none", "keine Adresse", "", "")
            return
        mod._chk_busy = True
        sub = targets[0][0] + ((":%s" % targets[0][1]) if targets[0][1] else "")
        if len(targets) > 1:
            sub = "%d Adressen" % len(targets)
        if self.overview.tiles.get(mod, {}).get("state") in (None, "wait", "none"):
            self._set_status(mod, "wait", "pr\u00fcfe ...", sub, "")

        def work():
            res = [None] * len(targets)

            def one(k):
                res[k] = probe(*targets[k])
            th = [threading.Thread(target=one, args=(k,), daemon=True) for k in range(len(targets))]
            for t in th:
                t.start()
            for t in th:
                t.join(6)
            return [r or (False, None, "Zeit\u00fcberschreitung") for r in res]

        def done(res, err):
            mod._chk_busy = False
            if err is not None or not res:
                self._set_status(mod, "bad", "Pr\u00fcfung fehlgeschlagen", sub, "")
                return
            ok = [r for r in res if r[0]]
            ms = [r[1] for r in ok if r[1] is not None]
            avg = (sum(ms) / len(ms)) if ms else None
            mtxt = "" if avg is None else ("< 1 ms" if avg < 1 else "%.0f ms" % avg)
            if len(ok) == len(res):
                self._set_status(mod, "ok", "erreichbar" if len(res) == 1
                                 else "alle %d erreichbar" % len(res), sub, mtxt)
            elif ok:
                self._set_status(mod, "part", "%d von %d erreichbar" % (len(ok), len(res)), sub, mtxt)
            else:
                self._set_status(mod, "bad", "nicht erreichbar", sub,
                                 res[0][2] if len(res) == 1 else "")
        run_bg(work, done)

    def mark_wait(self, mod):
        t = self.overview.tiles.get(mod)
        self._set_status(mod, "wait", "pr\u00fcfe ...", None, "")

    def _set_status(self, mod, state, text, sub, ms):
        if mod not in self._modules:                     # v1.14.0: inzwischen deaktiviert
            return
        old = self._tile_info.get(mod) or ("", "", "", "")
        self._tile_info[mod] = (state, text, sub if sub is not None else old[2], ms or "")
        self.overview.set_tile(mod, state, text, sub, ms)
        col = STATE_COL.get(state, APPLE["gray"])
        pill = getattr(mod, "_pill", None)
        if pill is not None:
            try:
                pill.winfo_exists()
            except Exception:
                pill = None
        if pill is not None:
            if state in ("ok", "part", "bad"):
                pill.configure(text="\u25cf  %s%s" % (text, ("  \u00b7  " + ms) if ms else ""), fg=col)
            elif state == "wait":
                pill.configure(text="\u25cf  pr\u00fcfe ...", fg=col)
            else:
                pill.configure(text="", fg=col)
        label = getattr(mod, "_label", None)
        if label:
            try:
                dot = col if state in ("ok", "part", "bad") else None
                ico = apple_icon_badge(self._icon_col.get(label, APPLE["gray"]), 24, label, dot)
                self.main_nb.tab(mod._page, image=ico)
            except Exception:
                pass

    def save_all(self):
        for m in getattr(self, "_modules", []):
            fn = getattr(m, "save_state", None)
            if callable(fn):
                try:
                    fn()
                except Exception:
                    pass

    def _on_close(self):
        self.save_all()
        try:
            self.mobile.stop()
        except Exception:
            pass
        for m in list(self._modules):
            fn = getattr(m, "shutdown", None)
            if callable(fn):
                try:
                    fn()
                except Exception:
                    pass
        self.destroy()


def main():
    print("[INIT] %s v%s  -  %s" % (APP_NAME, VERSION, COPYRIGHT))
    print("       " + LICENSE_NOTE)
    print("       Audio(Stegos): %s | Quelle: %s | Starter: %s | Geraete: %s"
          % ("an" if HAVE_AUDIO else "aus", CORE_SOURCE, LAUNCHER_VER or "-", dev_config_path()))
    if not lic_gate_start():          # v1.18.0
        print("[LIZENZ] Kein gueltiger Lizenzschluessel - Programm beendet.")
        return
    app = StudioApp()
    app.mainloop()


if __name__ == "__main__":
    main()
