@echo off
echo পাইথন ফাইল ডাম্পিং শুরু হচ্ছে...
echo.

:: আউটপুট ফাইল
set output=python_codes.txt

:: হেডার যোগ করা
echo ==================== > %output%
echo পাইথন কোডসমূহ >> %output%
echo ==================== >> %output%
echo. >> %output%

:: সব পাইথন ফাইল খোঁজা
for %%f in (*.py) do (
    echo ফাউন্ড: %%f
    echo. >> %output%
    echo [%%f] >> %output%
    echo -------------------- >> %output%
    type "%%f" >> %output%
    echo. >> %output%
)

echo.
echo সম্পন্ন! ফাইল তৈরি হয়েছে: %output%
pause