@echo off
title Lailla debug
set "DEST=%LOCALAPPDATA%\Lailla"
if exist "%DEST%\lailla\main.py" (
  py -3 "%DEST%\lailla\main.py" 2>nul || python "%DEST%\lailla\main.py"
) else (
  py -3 "%~dp0main.py" 2>nul || python "%~dp0main.py"
)
echo.
echo (any error above is what to screenshot)
pause
