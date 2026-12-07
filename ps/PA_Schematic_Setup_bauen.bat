@echo off
rem PA Schematic - Setup.exe bauen
rem Baut zuerst PA_Schematic.exe (echte Windows-EXE, kein Python noetig) und daraus
rem PA_Schematic_Setup_v<Version>.exe - auch nach dem Produkt-Key-Eintrag. Protokoll: Setup_bauen\bau_protokoll.txt
rem Autor: T. Pfeiffer
setlocal
cd /d "%~dp0"
rem ---- passendes Python suchen: 3.10 bis 3.14, NICHT die free-threaded-Variante (3.14t);
rem      ohne passendes Python wird einmalig ein eigenes Python 3.12 nach Setup_bauen\py geladen
set "PY="
for %%C in ("py -3.12" "py -3.13" "py -3.11" "py -3.14" "py -3.10" "python") do if not defined PY call :probe %%~C
if not defined PY call :eigenes
if not defined PY (
  echo FEHLER: Kein Python gefunden und der Download hat nicht geklappt. Internet pruefen.
  pause
  exit /b 1
)
echo Python: %PY%
set PYTHONIOENCODING=utf-8
%PY% -u PA_Schematic_Setup_bauen.py --log "%~dp0Setup_bauen\bau_protokoll.txt" %*
set RC=%ERRORLEVEL%
echo.
pause
exit /b %RC%

:probe
%* -c "import sys,sysconfig;sys.exit(0 if sys.version_info[:2]>=(3,10) and not sysconfig.get_config_var('Py_GIL_DISABLED') else 1)" >nul 2>nul && set "PY=%*"
exit /b 0

:eigenes
set "OWN=%~dp0Setup_bauen\py\python\python.exe"
if exist "%OWN%" (
  set PY="%OWN%"
  exit /b 0
)
echo Kein passendes Python gefunden - Python 3.12 wird einmalig heruntergeladen ...
if not exist "%~dp0Setup_bauen\py" mkdir "%~dp0Setup_bauen\py"
powershell -NoProfile -Command "[Net.ServicePointManager]::SecurityProtocol='Tls12'; Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/astral-sh/python-build-standalone/releases/download/20260718/cpython-3.12.13%%2B20260718-x86_64-pc-windows-msvc-install_only_stripped.tar.gz' -OutFile '%TEMP%\pa_python.tar.gz'"
tar -xzf "%TEMP%\pa_python.tar.gz" -C "%~dp0Setup_bauen\py"
del "%TEMP%\pa_python.tar.gz" >nul 2>nul
if exist "%OWN%" set PY="%OWN%"
exit /b 0
