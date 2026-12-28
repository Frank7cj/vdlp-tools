# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['C:\\Users\\frank\\Documents\\personal\\vdlp-tools\\src\\main.py'],
    pathex=['C:\\Users\\frank\\Documents\\personal\\vdlp-tools\\src'],
    binaries=[],
    datas=[('C:\\Users\\frank\\Documents\\personal\\vdlp-tools\\assets', 'assets'), ('C:\\Users\\frank\\Documents\\personal\\vdlp-tools\\bin\\gs', 'bin/gs')],
    hiddenimports=[],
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
    a.binaries,
    a.datas,
    [],
    name='Docu-Profe',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['C:\\Users\\frank\\Documents\\personal\\vdlp-tools\\assets\\logo.ico'],
)
