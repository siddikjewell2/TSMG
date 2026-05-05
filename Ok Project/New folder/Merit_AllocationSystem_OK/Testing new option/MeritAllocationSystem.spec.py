# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# numpy এর জন্য hidden imports সংগ্রহ করুন
numpy_hidden = collect_submodules('numpy')
numpy_datas = collect_data_files('numpy')

a = Analysis(
    ['main.py'],
    pathex=['F:\\TSMG\\New folder\\Deepseek_20-2-26 till 3_42 pm\\Deepseek_20-2-26 till 3_42 pm\\MeritAllocationSystem'],
    binaries=[],
    datas=[
        ('assets', 'assets'),
        ('auth', 'auth'),
        ('database', 'database'),
        ('backup', 'backup'),
        ('dialogs', 'dialogs'),
    ] + numpy_datas,  # numpy ডাটা যোগ করুন
    hiddenimports=[
        'PyQt6',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'pandas',
        'openpyxl',
        'xlrd',
        'auth.users',
        'auth.login_window',
        'dashboard',
        'data_loader',
        'exporter',
        'allocator',
        'quota_loader',
        'backup.backup_manager',
        'dialogs.export_options_dialog',
        'dialogs.renewal_dialog',
        'dialogs.admin_panel',
        'dialogs.trade_distribution_window',
    ] + numpy_hidden,  # numpy hidden imports যোগ করুন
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