#!/usr/bin/env bash
# PA Schematic - Update-Datei (*.psupdate) bauen - Linux
# Version : 1.0.0   Autor: T. Pfeiffer
HERE="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
cd "$HERE" || exit 1
PY=python3
[ -x .venv/bin/python ] && PY=.venv/bin/python
exec "$PY" PA_Schematic_Update_bauen.py "$@"
