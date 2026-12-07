@echo off
rem Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
rem ==========================================================================
rem  PA SchemaCAD - EXE erzeugen mit PyInstaller                 Autor: T. Pfeiffer
rem  Ergebnis: Ordner dist\PA_SchemaCAD\ mit PA_SchemaCAD.exe - Ordner komplett kopieren
rem  Die EXE enthaelt alles (Python, Qt, VTK, OpenCascade, Programm) - auf dem Ziel-PC wird nichts gebraucht.
rem  Das Setup dazu: makensis PA_SchemaCAD_Setup_exe.nsi (Ordner dist\PA_SchemaCAD).
rem  Sie wird nur EINMAL gebaut - neue Versionen kommen als Update-Datei
rem  PA_SchemaCAD_vX.Y.Z.pscupdate (Hilfe > Info und Update, F12).
rem ==========================================================================
chcp 65001 >nul
cd /d "%~dp0"
echo PA SchemaCAD - suche Python ...
set "CHK=import sys,struct,sysconfig; sys.exit(0 if (3,10)<=sys.version_info[:2]<=(3,14) and struct.calcsize('P')==8 and not sysconfig.get_config_var('Py_GIL_DISABLED') else 1)"
set PY=
for %%V in (3.14 3.13 3.12 3.11 3.10) do call :probe %%V
if defined PY goto havepy
python -c "%CHK%" >nul 2>&1
if not errorlevel 1 set PY=python
if defined PY goto havepy
echo.
echo Es wurde kein passendes Python gefunden.
echo PA SchemaCAD braucht Python 3.10 bis 3.14 in 64 Bit, nicht die Variante freethreaded.
echo Gefunden wurde:
py -0 2>nul
python --version 2>nul
echo.
echo Bitte von python.org den Windows installer 64-bit laden und installieren,
echo danach diese Datei noch einmal starten.
goto ende

:havepy
echo Verwende: %PY%
if not exist .venv\Scripts\python.exe goto mkvenv
.venv\Scripts\python.exe -c "%CHK%" >nul 2>&1
if not errorlevel 1 goto venvok
echo Alte Arbeitsumgebung passt nicht - wird neu angelegt ...
rmdir /s /q .venv

:mkvenv
echo Lege Arbeitsumgebung .venv an ...
%PY% -m venv .venv
if errorlevel 1 echo Die Arbeitsumgebung konnte nicht angelegt werden.
if errorlevel 1 goto ende

:venvok
call .venv\Scripts\activate.bat
echo [1/3] Installiere Pakete - einmalig, ca. 1 GB, dauert einige Minuten ...
python -m pip install --upgrade pip >nul
python -m pip install cadquery ezdxf PySide6 matplotlib numpy qrcode zstandard openpyxl pypdf pypdfium2 pyinstaller
if errorlevel 1 echo Fehler bei der Paketinstallation
if errorlevel 1 goto ende

echo [2/3] Erzeuge EXE ...
python PA_SchemaCAD_EXE_bauen.py . dist
if errorlevel 1 echo Fehler beim Erzeugen der EXE
if errorlevel 1 goto ende

echo [3/3] Fertig.
echo.
echo   Programm:  %~dp0dist\PA_SchemaCAD\PA_SchemaCAD.exe
echo   Den ganzen Ordner dist\PA_SchemaCAD kopieren oder verknuepfen.
echo.
pause
exit /b 0

:ende
echo.
pause
exit /b 1

:probe
if defined PY exit /b 0
py -V:%1 -c "%CHK%" >nul 2>&1
if not errorlevel 1 set PY=py -V:%1
exit /b 0
