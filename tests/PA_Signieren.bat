@echo off
rem Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
rem PA SchemaCAD 2.1.0 - PA_Signieren 1.0.0: Code-Signatur fuer PA_SchemaCAD.exe, Setup und Deinstaller
rem Startet PA_Signieren.exe (liegt daneben). Ohne Angaben erscheint das Menue.
if exist "%SystemRoot%\System32\chcp.com" "%SystemRoot%\System32\chcp.com" 65001 >nul
cd /d "%~dp0"
if exist "%~dp0PA_Signieren.exe" (
  "%~dp0PA_Signieren.exe" %*
  goto ende
)
echo PA_Signieren.exe fehlt - bitte den ganzen Ordner Entwicklung aus der ZIP benutzen.
:ende
if not "%~1"=="" pause
