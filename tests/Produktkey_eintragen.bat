@echo off
rem Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
rem PA SchemaCAD 2.1.0 - Produkt-Key fuer PY-SCHEMACAD in Update-Datei, Setup und Installation eintragen
rem Braucht weder PATH noch ein installiertes Python: zuerst Produktkey_eintragen.exe (liegt daneben),
rem sonst ein Python an festen Orten (PA SchemaCAD, Python-Installationen, py-Starter).
if exist "%SystemRoot%\System32\chcp.com" "%SystemRoot%\System32\chcp.com" 65001 >nul
cd /d "%~dp0"
if exist "%~dp0Produktkey_eintragen.exe" (
  "%~dp0Produktkey_eintragen.exe" %* --ohne-pause
  goto ende
)
set "PY="
for /f "tokens=2,*" %%a in ('"%SystemRoot%\System32\reg.exe" query "HKCU\Software\PA SchemaCAD Setup" /v Programm 2^>nul ^| "%SystemRoot%\System32\findstr.exe" /i Programm') do if exist "%%b\python\python.exe" set "PY=%%b\python\python.exe"
if not defined PY if exist "%LOCALAPPDATA%\Programs\PA SchemaCAD\python\python.exe" set "PY=%LOCALAPPDATA%\Programs\PA SchemaCAD\python\python.exe"
if not defined PY if exist "%USERPROFILE%\Documents\PA SchemaCAD\python\python.exe" set "PY=%USERPROFILE%\Documents\PA SchemaCAD\python\python.exe"
if not defined PY for /d %%d in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%d\python.exe" set "PY=%%d\python.exe"
if not defined PY for /d %%d in ("%ProgramFiles%\Python3*") do if exist "%%d\python.exe" set "PY=%%d\python.exe"
if not defined PY if exist "%SystemRoot%\py.exe" set "PY=%SystemRoot%\py.exe"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Launcher\py.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Launcher\py.exe"
if not defined PY (
  echo Produktkey_eintragen.exe fehlt hier und kein Python gefunden.
  echo Bitte den ganzen Ordner Entwicklung aus der ZIP benutzen - darin liegt Produktkey_eintragen.exe.
  goto ende
)
"%PY%" "%~dp0Produktkey_eintragen.py" %*
:ende
echo.
pause
