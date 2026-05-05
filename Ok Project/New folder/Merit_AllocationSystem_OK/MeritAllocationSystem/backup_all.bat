@echo off
cd /d F:\TSMG\Deepseek\MeritAllocationSystem
set output=complete_project_dump.txt

echo ============================================== > %output%
echo MERIT ALLOCATION SYSTEM - COMPLETE PROJECT DUMP >> %output%
echo ============================================== >> %output%
echo Dump Date: %date% %time% >> %output%
echo Source: F:\TSMG\Deepseek\MeritAllocationSystem >> %output%
echo ============================================== >> %output%
echo. >> %output%

echo ===== PROJECT TREE ===== >> %output%
tree /F /A >> %output%
echo. >> %output%
echo. >> %output%

echo ===== PYTHON CODE ===== >> %output%
echo. >> %output%

set count=0
for /r %%f in (*.py) do (
    set /a count+=1
    echo Processing: %%f
    echo. >> %output%
    echo ----- FILE: %%f ----- >> %output%
    type "%%f" >> %output%
    echo. >> %output%
)

echo. >> %output%
echo ===== SUMMARY ===== >> %output%
echo Total Python Files: %count% >> %output%
echo Dump completed at: %date% %time% >> %output%
echo ============================================== >> %output%

echo.
echo ✅ Complete dump created: %output%
echo 📊 Total files: %count%
pause