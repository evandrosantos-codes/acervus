# -*- mode: python ; coding: utf-8 -*-
# Gera o executavel no sistema em que for rodado: Windows, Linux ou macOS (.app).

import os
import sys

MAC = sys.platform == "darwin"
ICON = "assets/app_icon.png" if MAC else "assets/app_icon.ico"

a = Analysis(
    ["main.py"],
    pathex=["src"],
    datas=[("assets/app_icon.ico", "assets")],
)

bad_qt_runtime_dlls = {"icuuc.dll", "icudt78.dll"}
a.binaries = [
    entry
    for entry in a.binaries
    if os.path.basename(entry[0]).lower() not in bad_qt_runtime_dlls
    and os.path.basename(entry[1]).lower() not in bad_qt_runtime_dlls
]

pyz = PYZ(a.pure)

if MAC:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="Acervus", console=False, icon=ICON)
    coll = COLLECT(exe, a.binaries, a.datas, name="Acervus")
    app = BUNDLE(
        coll,
        name="Acervus.app",
        icon=ICON,
        bundle_identifier="br.evandrosantos.acervus",
    )
else:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="Acervus", console=False, icon=ICON)
