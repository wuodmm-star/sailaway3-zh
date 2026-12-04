@echo off
rem Restore original Sailaway III files from the backup (undo the Chinese test patch).
set "D=F:\SteamLibrary\steamapps\common\Sailaway III\Sailaway III Windows desktop 64-bit_Data"
set "B=%~dp0backup"
tasklist /FI "IMAGENAME eq Sailaway III Windows desktop 64-bit.exe" | find /I "Sailaway" >nul && (
  echo Please close Sailaway III first.
  pause
  exit /b 1
)
xcopy "%B%\*" "%D%\" /E /Y /Q
echo.
echo Original files restored.
pause
