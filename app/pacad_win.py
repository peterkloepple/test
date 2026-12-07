# -*- coding: utf-8 -*-
# PA CAD - window placement v5.9.2
# Author: T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
"""Work windows (assembly, drawing, sketch, plan) open exactly over the main window, in its size."""
from PySide6.QtCore import Qt


def over_main(win, ref=None):
    """put win over the window it was opened from: same screen, same position, same size (maximised if that is)"""
    try:
        top = (ref or win.parentWidget()).window()
    except Exception:
        return
    try:
        if top.isMaximized() or top.isFullScreen():
            scr = top.screen()
            if scr is not None:
                win.setGeometry(scr.availableGeometry().adjusted(40, 40, -40, -40))
            win.setWindowState(win.windowState() | Qt.WindowMaximized)
        else:
            win.setGeometry(top.geometry())
    except Exception:
        pass
