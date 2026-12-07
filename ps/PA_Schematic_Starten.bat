@echo off
rem ==========================================================================
rem PA Schematic - direkt mit Python starten (ohne EXE)
rem Sucht ein passendes Python, installiert fehlende Pakete und startet das
rem Programm. Fehlermeldungen bleiben im Fenster stehen.
rem Autor: T. Pfeiffer
rem ==========================================================================
setlocal
cd /d "%~dp0"
set PY=
for %%C in ("py -3.13" "py -3.12" "py -3.11" "py -3.10" "py -3.14" "py -3" "python") do if not defined PY call :probe %%~C
if not defined PY goto keinpython
%PY% -c "import PySide6, openpyxl" >nul 2>&1
if errorlevel 1 (
  echo Pakete PySide6 und openpyxl werden einmalig installiert ...
  %PY% -m pip install --upgrade PySide6 openpyxl
  if errorlevel 1 goto fehler
)
set SRC=PA_Schematic_Start.py
if not exist "%SRC%" for %%F in (PA_Schematic_v*.py) do set SRC=%%F
if not exist "%SRC%" goto keinprogramm
echo Starte %SRC% ...
%PY% "%SRC%" %*
if errorlevel 1 goto fehler
exit /b 0
:fehler
echo.
echo FEHLER. Meldungen oben pruefen.
pause
exit /b 1
:keinprogramm
echo.
echo FEHLER: In diesem Ordner liegt weder PA_Schematic_Start.py noch PA_Schematic_v...py.
pause
exit /b 1
:keinpython
echo.
echo FEHLER: Kein passendes Python gefunden.
echo Gefunden wurde nur die free-threaded-Variante (Python314t) oder gar kein Python.
echo Fuer PySide6 wird ein normales Python 3.10 bis 3.14 gebraucht.
echo.
echo So geht es:
echo  1. Python 3.13 von https://www.python.org/downloads/ laden und installieren.
echo  2. Im Installer "Add python.exe to PATH" anhaken.
echo  3. Die Option "free-threaded" NICHT anhaken.
echo  4. Diese Datei noch einmal starten.
pause
exit /b 1
:probe
%* -c "import sys,sysconfig;sys.exit(0 if sys.version_info[:2]>=(3,10) and not sysconfig.get_config_var('Py_GIL_DISABLED') else 1)" >nul 2>&1
if not errorlevel 1 set PY=%*
exit /b 0
