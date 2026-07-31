# -*- mode: python ; coding: utf-8 -*-
"""Збірка «Акінатор Ігор» у standalone .exe (one-folder) через PyInstaller.

Збирає ursina/panda3d з усіма даними + наші ресурси (шрифт, звуки, база ігор).
Результат: dist/AkinatorIgor/AkinatorIgor.exe (+ файли поряд).

Збірка:  py -m PyInstaller akinator.spec --noconfirm
"""

from PyInstaller.utils.hooks import collect_all

datas, binaries, hiddenimports = [], [], []
for _pkg in ("ursina", "panda3d", "direct"):
    _d, _b, _h = collect_all(_pkg)
    datas += _d
    binaries += _b
    hiddenimports += _h

# наші ресурси (поряд із .exe всередині папки збірки)
datas += [
    ("arial.ttf", "."),
    ("games_data.json", "."),
    ("assets", "assets"),
]
hiddenimports += ["numpy"]

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=["customtkinter"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="AkinatorIgor",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,         # без чорного консольного вікна (звичайна гра)
    disable_windowed_traceback=False,
)
# one-file: усе всередині одного EXE (COLLECT не потрібен)
