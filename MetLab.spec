# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

ctk_datas, ctk_binaries, ctk_hiddenimports = collect_all('customtkinter')

a = Analysis(
    ['main.py'],
    pathex=['.', 'SerieTaylor'],
    binaries=ctk_binaries,
    datas=ctk_datas + [
        ('SerieTaylor/math_engine.py', 'SerieTaylor'),
        ('SerieTaylor/taylor_engine.py', 'SerieTaylor'),
    ],
    hiddenimports=ctk_hiddenimports + [
        'math_engine',
        'taylor_engine',
        'sympy',
        'numpy',
        'matplotlib',
        'matplotlib.backends.backend_tkagg',
        'PIL._tkinter_imaging',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='MetLab',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='MetLab',
)
