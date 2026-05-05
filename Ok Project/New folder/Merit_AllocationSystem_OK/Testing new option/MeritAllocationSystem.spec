# -*- mode: python ; coding: utf-8 -*-

import sys
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# numpy এবং pandas এর জন্য hidden imports সংগ্রহ করুন
numpy_hidden = collect_submodules('numpy')
numpy_datas = collect_data_files('numpy')
pandas_hidden = collect_submodules('pandas')
pandas_datas = collect_data_files('pandas')

a = Analysis(
    ['main.py'],
    pathex=['F:\\siddik parsonal\\TSMG\\Deepseek Project\\New folder\\Deepseek_20-2-26 till 3_42 pm\\MeritAllocationSystem'],
    binaries=[],
    datas=[
        ('assets/*.png', 'assets'),
        ('assets/*.ico', 'assets'),
        ('assets/*.txt', 'assets'),
        ('auth/*.py', 'auth'),
        ('backup/*.py', 'backup'),
        ('dialogs/*.py', 'dialogs'),
    ] + numpy_datas + pandas_datas,
    hiddenimports=[
        'PyQt6',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'openpyxl',
        'xlrd',
    ] + numpy_hidden + pandas_hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='MeritAllocationSystem',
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
    icon='assets/logo.ico'
)