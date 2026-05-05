@echo off
echo ========================================
echo Merit Allocation System - Release Packager
echo ========================================
echo.

:: 1. Clean old builds
echo Cleaning old builds...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
rmdir /s /q installer_output 2>nul
rmdir /s /q MeritAllocationSystem_Release 2>nul
del /q *.zip 2>nul
del /q *.spec 2>nul

:: 2. Build EXE
echo.
echo Building EXE...
python -m PyInstaller --name "MeritAllocationSystem_TSMG" --windowed --onefile --add-data "assets;assets" --add-data "database;database" --add-data "auth;auth" --add-data "dialogs;dialogs" --add-data "license;license" main.py

:: 3. Create distribution folder
echo.
echo Creating distribution package...
mkdir MeritAllocationSystem_Release
copy "dist\MeritAllocationSystem_TSMG.exe" "MeritAllocationSystem_Release\"

:: 4. Copy assets
echo Copying assets...
xcopy "assets" "MeritAllocationSystem_Release\assets\" /E /I

:: 5. Copy sample files (if exists)
if exist "Trade Sample\Sample" (
    echo Copying sample files...
    xcopy "Trade Sample\Sample" "MeritAllocationSystem_Release\Sample\" /E /I
)

:: 6. Create README
echo Creating README...
echo Merit Allocation System v2.0 > MeritAllocationSystem_Release\README.txt
echo ================================ >> MeritAllocationSystem_Release\README.txt
echo. >> MeritAllocationSystem_Release\README.txt
echo Default Login: admin / admin123 >> MeritAllocationSystem_Release\README.txt
echo. >> MeritAllocationSystem_Release\README.txt
echo Developer: মোঃ আবু বকর ছিদ্দিক >> MeritAllocationSystem_Release\README.txt
echo Phone: 01646236310, 01919250491 >> MeritAllocationSystem_Release\README.txt
echo Email: siddikjewell2@gmail.com >> MeritAllocationSystem_Release\README.txt

:: 7. Create ZIP
echo.
echo Creating ZIP archive...
powershell Compress-Archive -Path "MeritAllocationSystem_Release" -DestinationPath "MeritAllocationSystem_TSMG_v2.0.zip" -Force

:: 8. Done
echo.
echo ========================================
echo Release package created successfully!
echo File: MeritAllocationSystem_TSMG_v2.0.zip
echo ========================================
pause