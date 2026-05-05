@echo off
echo Building Merit Allocation System with Asset Loader...
echo.

echo Step 1: Cleaning old builds...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del /q *.spec 2>nul

echo Step 2: Building EXE with assets...
python -m PyInstaller ^
    --name "MeritAllocationSystem_TSMG" ^
    --windowed ^
    --onefile ^
    --add-data "assets;assets" ^
    --add-data "database;database" ^
    --add-data "auth;auth" ^
    --add-data "dialogs;dialogs" ^
    --add-data "license;license" ^
    --hidden-import PyQt6 ^
    --hidden-import PyQt6.QtCore ^
    --hidden-import PyQt6.QtGui ^
    --hidden-import PyQt6.QtWidgets ^
    --hidden-import PyQt6.sip ^
    --hidden-import pandas ^
    --hidden-import openpyxl ^
    --hidden-import matplotlib ^
    --hidden-import numpy ^
    --hidden-import auth.users ^
    --hidden-import auth.login_window ^
    --hidden-import dialogs.trade_distribution_window ^
    --hidden-import license.license_manager ^
    --hidden-import asset_loader ^
    main.py

echo.
echo Build Complete!
echo EXE Location: dist\MeritAllocationSystem_TSMG.exe
pause