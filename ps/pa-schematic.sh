#!/usr/bin/env bash
# ==========================================================================
# PA Schematic - Linux: direkt aus dem Quellcode starten (ohne gebautes Programm)
# Version : 1.0.0
# Autor   : T. Pfeiffer
# Sucht ein passendes Python, legt beim ersten Start die Arbeitsumgebung .venv
# an, installiert fehlende Pakete und startet ueber den Starter, damit
# eingespielte Updates (*.psupdate) genauso laufen wie unter Windows.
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

VENV="${PA_VENV:-$HERE/.venv}"
[ -w "$HERE" ] || VENV="${XDG_DATA_HOME:-$HOME/.local/share}/PA_Schematic/venv"
need_venv "$VENV" || exit 1
if ! "$VENV/bin/python" -c "import PySide6, openpyxl, pypdf" >/dev/null 2>&1; then
  echo "Pakete werden einmalig installiert (PySide6, openpyxl, pypdf) ..."
  "$VENV/bin/python" -m pip install --upgrade PySide6 openpyxl pypdf || {
    echo; echo "FEHLER: Pakete konnten nicht installiert werden (Internet?)."; exit 1; }
fi
qt_libs_check
SRC="PA_Schematic_Start.py"
if [ ! -f "$SRC" ]; then
  SRC="$(ls PA_Schematic_v*.py 2>/dev/null | sort -V | tail -n 1)"
fi
[ -n "$SRC" ] && [ -f "$SRC" ] || { echo "FEHLER: weder PA_Schematic_Start.py noch PA_Schematic_v...py in $HERE"; exit 1; }
echo "Starte $SRC ..."
exec "$VENV/bin/python" "$HERE/$SRC" "$@"
