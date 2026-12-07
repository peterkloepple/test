#!/usr/bin/env bash
# ==========================================================================
# PA Schematic - Linux-Setup
# Version : 1.0.0
# Autor   : T. Pfeiffer
# Installiert PA Schematic fuer den angemeldeten Benutzer:
#   Programm     ~/.local/opt/PA_Schematic   (mit --system: /opt/PA_Schematic)
#   Befehl       ~/.local/bin/pa-schematic
#   Startmenue   Eintrag "PA Schematic", Symbol, Dateizuordnung *.paschem / *.psupdate
#   Daten        Dokumente/PA Schematic (wie unter Windows, bleibt beim Deinstallieren)
# Aufruf:
#   ./PA_Schematic_Linux_Setup.sh                 Quellcode-Version (Python-Arbeitsumgebung)
#   ./PA_Schematic_Linux_Setup.sh --programm      gebautes Programm aus dist/ (PA_Schematic_Linux_bauen.sh)
#   ./PA_Schematic_Linux_Setup.sh --ohne-pakete   keine Systempakete installieren (kein sudo)
#   ./PA_Schematic_Linux_Setup.sh --system        fuer alle Benutzer nach /opt (braucht sudo)
#   ./PA_Schematic_Linux_Setup.sh --deinstallieren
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

# --- Systempakete ----------------------------------------------------------
pkg_install() {
  # $1 apt-Liste, $2 dnf-Liste, $3 zypper-Liste, $4 pacman-Liste
  local SUDO=""
  [ "$(id -u)" -ne 0 ] && SUDO="sudo"
  if command -v apt-get >/dev/null 2>&1; then
    echo "Systempakete (apt): $1"; $SUDO apt-get update -qq; $SUDO apt-get install -y $1
  elif command -v dnf >/dev/null 2>&1; then
    echo "Systempakete (dnf): $2"; $SUDO dnf install -y $2
  elif command -v zypper >/dev/null 2>&1; then
    echo "Systempakete (zypper): $3"; $SUDO zypper --non-interactive install $3
  elif command -v pacman >/dev/null 2>&1; then
    echo "Systempakete (pacman): $4"; $SUDO pacman -S --needed --noconfirm $4
  else
    echo "HINWEIS: Paketverwaltung nicht erkannt - Systempakete bitte von Hand installieren."
    return 1
  fi
}
refresh_desktop() {
  command -v update-mime-database >/dev/null 2>&1 && update-mime-database "$DATA/mime" >/dev/null 2>&1
  command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$DATA/applications" >/dev/null 2>&1
  command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -q -t "$DATA/icons/hicolor" >/dev/null 2>&1
  true
}

MODE=quelle; PKGS=1; SYSTEM=0; REMOVE=0
for a in "$@"; do
  case "$a" in
    --programm) MODE=programm ;;
    --ohne-pakete) PKGS=0 ;;
    --system) SYSTEM=1 ;;
    --deinstallieren) REMOVE=1 ;;
    -h|--hilfe|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "Unbekannte Option: $a"; exit 1 ;;
  esac
done
if [ "$SYSTEM" = 1 ]; then
  [ "$(id -u)" -eq 0 ] || { echo "--system bitte mit sudo starten."; exit 1; }
  PREFIX=/opt/PA_Schematic; BIN=/usr/local/bin; DATA=/usr/share
else
  PREFIX="$HOME/.local/opt/PA_Schematic"; BIN="$HOME/.local/bin"; DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
fi

if [ "$REMOVE" = 1 ]; then
  echo "PA Schematic wird entfernt (Daten unter Dokumente/PA Schematic bleiben) ..."
  rm -rf "$PREFIX" "$BIN/pa-schematic" "$DATA/applications/pa-schematic.desktop" \
         "$DATA/mime/packages/pa-schematic.xml" "$DATA/icons/hicolor/256x256/apps/pa-schematic.png"
  refresh_desktop
  echo "Fertig."; exit 0
fi

echo "=== PA Schematic - Linux-Setup ($MODE) nach $PREFIX"
if [ "$PKGS" = 1 ]; then
  echo "[1/5] Systempakete (Qt-Bibliotheken, Schriften, Schluesselbund) - fragt evtl. nach dem Passwort ..."
  pkg_install \
    "python3 python3-venv python3-pip libxcb-cursor0 libegl1 libgl1 libxkbcommon-x11-0 libsecret-tools zenity xdg-utils fonts-noto-core fonts-liberation fonts-crosextra-carlito" \
    "python3 xcb-util-cursor mesa-libEGL libxkbcommon-x11 libsecret zenity xdg-utils google-noto-sans-fonts liberation-sans-fonts google-carlito-fonts" \
    "python3 libxcb-cursor0 libEGL1 libxkbcommon-x11-0 libsecret-tools zenity xdg-utils google-noto-sans-fonts liberation-fonts google-carlito-fonts" \
    "python xcb-util-cursor libglvnd libxkbcommon-x11 libsecret zenity xdg-utils noto-fonts ttf-liberation ttf-carlito" \
    || echo "HINWEIS: Systempakete nicht vollstaendig - weiter."
else
  echo "[1/5] Systempakete uebersprungen"
fi

echo "[2/5] Programmdateien kopieren ..."
mkdir -p "$PREFIX" "$BIN"
if [ "$MODE" = programm ]; then
  [ -x dist/PA_Schematic ] || { echo "FEHLER: dist/PA_Schematic fehlt - zuerst ./PA_Schematic_Linux_bauen.sh"; exit 1; }
  cp -f dist/PA_Schematic "$PREFIX/PA_Schematic"
  chmod 755 "$PREFIX/PA_Schematic"
  LAUNCH="$PREFIX/PA_Schematic"
else
  cp -f PA_Schematic_Start.py PA_Schematic_v*.py pa-schematic.sh "$PREFIX/"
  chmod 755 "$PREFIX/pa-schematic.sh"
  LAUNCH="$PREFIX/pa-schematic.sh"
fi
for f in PA_Schematic_Handbuch.pdf LIZENZ.txt Lizenzvertrag_T_Pfeiffer_v1.1.0.pdf PA_Schematic_Linux_Anleitung.pdf PA_Schematic.png PA_Schematic_Update_bauen.py PA_Schematic_Update_bauen.sh; do
  [ -f "$f" ] && cp -f "$f" "$PREFIX/"
done
for d in vorlagen_qsys Beispiel; do
  [ -d "$d" ] && { rm -rf "$PREFIX/$d"; cp -r "$d" "$PREFIX/"; }
done

if [ "$MODE" = quelle ]; then
  echo "[3/5] Python-Arbeitsumgebung und Pakete (einmalig, ca. 300 MB) ..."
  need_venv "$PREFIX/.venv" || exit 1
  "$PREFIX/.venv/bin/python" -m pip install --upgrade PySide6 openpyxl pypdf || { echo "FEHLER bei den Paketen"; exit 1; }
else
  echo "[3/5] Arbeitsumgebung nicht noetig (gebautes Programm)"
fi

echo "[4/5] Befehl pa-schematic, Symbol, Dateizuordnung ..."
ln -sf "$LAUNCH" "$BIN/pa-schematic"
mkdir -p "$DATA/icons/hicolor/256x256/apps" "$DATA/mime/packages" "$DATA/applications"
[ -f PA_Schematic.png ] && cp -f PA_Schematic.png "$DATA/icons/hicolor/256x256/apps/pa-schematic.png"
cat > "$DATA/mime/packages/pa-schematic.xml" <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<mime-info xmlns="http://www.freedesktop.org/standards/shared-mime-info">
  <mime-type type="application/x-paschem">
    <comment>PA Schematic Plan</comment>
    <glob pattern="*.paschem"/>
    <icon name="pa-schematic"/>
  </mime-type>
  <mime-type type="application/x-psupdate">
    <comment>PA Schematic Update</comment>
    <glob pattern="*.psupdate"/>
    <icon name="pa-schematic"/>
  </mime-type>
</mime-info>
XML
cat > "$DATA/applications/pa-schematic.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=PA Schematic
GenericName=AV-Blockschaltbild
Comment=Blockschaltbild-Editor fuer AV-Signalfluss
Exec="$BIN/pa-schematic" %f
Icon=pa-schematic
Terminal=false
Categories=Graphics;Engineering;
MimeType=application/x-paschem;application/x-psupdate;
StartupWMClass=PA Schematic
DESK

echo "[5/5] Startmenue aktualisieren ..."
refresh_desktop
case ":$PATH:" in *":$BIN:"*) ;; *) echo "HINWEIS: $BIN steht nicht im PATH - einmal ab- und anmelden oder im Startmenue starten." ;; esac
echo
echo "Fertig. Start: Startmenue > PA Schematic   oder Terminal: pa-schematic"
