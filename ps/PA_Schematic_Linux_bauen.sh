#!/usr/bin/env bash
# ==========================================================================
# PA Schematic - Linux-Programm erzeugen (PyInstaller)
# Version : 1.0.0
# Autor   : T. Pfeiffer
# Ergebnis: dist/PA_Schematic (eine Datei, wie die Windows-EXE). Sie enthaelt
# den Starter + das Programm. Spaetere Versionen kommen als Update-Datei
# (*.psupdate) ueber Hilfe > Info und Update - kein neuer Bau noetig.
# ==========================================================================
set -u
HERE="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
cd "$HERE" || exit 1
# --- gemeinsame Funktionen (Python suchen, Arbeitsumgebung anlegen) ---------
# Autor: T. Pfeiffer
py_ok() {
  "$1" -c "import sys,struct,sysconfig; sys.exit(0 if (3,10)<=sys.version_info[:2]<=(3,14) and struct.calcsize('P')==8 and not sysconfig.get_config_var('Py_GIL_DISABLED') else 1)" >/dev/null 2>&1
}
find_python() {
  for c in python3.13 python3.12 python3.11 python3.14 python3.10 python3 python; do
    if command -v "$c" >/dev/null 2>&1 && py_ok "$(command -v "$c")"; then
      command -v "$c"; return 0
    fi
  done
  return 1
}
need_venv() {
  # $1 = Ordner der Arbeitsumgebung
  local venv="$1"
  if [ -x "$venv/bin/python" ] && py_ok "$venv/bin/python"; then return 0; fi
  [ -d "$venv" ] && { echo "Alte Arbeitsumgebung passt nicht - wird neu angelegt ..."; rm -rf "$venv"; }
  local PY
  PY="$(find_python)" || {
    echo
    echo "FEHLER: Kein passendes Python gefunden (3.10 bis 3.14, 64 Bit, nicht free-threaded)."
    echo "  Ubuntu/Debian: sudo apt install python3 python3-venv"
    echo "  Fedora:        sudo dnf install python3"
    echo "  openSUSE:      sudo zypper install python3"
    echo "  Arch:          sudo pacman -S python"
    return 1
  }
  echo "Lege Arbeitsumgebung an mit $PY ..."
  "$PY" -m venv "$venv" || {
    echo
    echo "FEHLER: Arbeitsumgebung konnte nicht angelegt werden."
    echo "  Ubuntu/Debian: sudo apt install python3-venv"
    return 1
  }
  "$venv/bin/python" -m pip install --upgrade pip >/dev/null
}
qt_libs_check() {
  # Qt 6.5+ braucht libxcb-cursor fuer X11
  if [ -z "${WAYLAND_DISPLAY:-}" ] && command -v ldconfig >/dev/null 2>&1; then
    if ! ldconfig -p 2>/dev/null | grep -q "libxcb-cursor.so.0"; then
      echo "HINWEIS: libxcb-cursor fehlt - Qt startet unter X11 evtl. nicht."
      echo "  Ubuntu/Debian: sudo apt install libxcb-cursor0"
      echo "  Fedora:        sudo dnf install xcb-util-cursor"
      echo "  Arch:          sudo pacman -S xcb-util-cursor"
    fi
  fi
}

CORE="$(ls PA_Schematic_v*.py 2>/dev/null | sort -V | tail -n 1)"
if [ ! -f PA_Schematic_Start.py ] || [ -z "$CORE" ]; then
  echo "FEHLER: Im selben Ordner muessen PA_Schematic_Start.py und PA_Schematic_v...py liegen."; exit 1
fi
echo "Ordner:   $HERE"
echo "Programm: $CORE"
VENV="$HERE/.venv"
need_venv "$VENV" || exit 1
echo "[1/3] Pakete installieren ..."
"$VENV/bin/python" -m pip install --upgrade PySide6 openpyxl pypdf pyinstaller || { echo "FEHLER bei der Paketinstallation"; exit 1; }
echo "[2/3] Programm bauen ..."
rm -rf build dist/PA_Schematic
HB=()
[ -f PA_Schematic_Handbuch.pdf ] && HB+=(--add-data "PA_Schematic_Handbuch.pdf:.")
[ -f LIZENZ.txt ] && HB+=(--add-data "LIZENZ.txt:.")
[ -f Lizenzvertrag_T_Pfeiffer_v1.1.0.pdf ] && HB+=(--add-data "Lizenzvertrag_T_Pfeiffer_v1.1.0.pdf:.")
[ -f PA_Schematic_Linux_Anleitung.pdf ] && HB+=(--add-data "PA_Schematic_Linux_Anleitung.pdf:.")
"$VENV/bin/python" -m PyInstaller --noconfirm --clean --onefile --windowed --name PA_Schematic \
  --add-data "$CORE:." "${HB[@]}" \
  --hidden-import PySide6.QtSvg --hidden-import PySide6.QtPrintSupport --hidden-import PySide6.QtNetwork --hidden-import PySide6.QtPdf \
  --collect-submodules openpyxl --collect-submodules pypdf \
  --exclude-module PySide6.QtWebEngineCore --exclude-module PySide6.QtWebEngineWidgets \
  --exclude-module PySide6.QtQml --exclude-module PySide6.QtQuick --exclude-module PySide6.Qt3DCore \
  --exclude-module PySide6.QtMultimedia --exclude-module PySide6.QtCharts --exclude-module PySide6.QtDataVisualization \
  --exclude-module tkinter \
  PA_Schematic_Start.py || { echo; echo "FEHLER beim Bauen. Meldungen oben pruefen."; exit 1; }
echo "[3/3] Fertig. Das Programm liegt in: $HERE/dist/PA_Schematic"
echo "Installieren (Startmenue, Dateizuordnung): ./PA_Schematic_Linux_Setup.sh --programm"
