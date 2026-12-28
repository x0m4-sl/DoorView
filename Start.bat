@echo off
cd /d "%~dp0"
py -3 -V >nul 2>&1
if errorlevel 1 goto fallback
py -3 door.py
goto done
:fallback
python -V >nul 2>&1
if errorlevel 1 goto missing
python door.py
goto done
:missing
echo Install Python 3 from https://www.python.org/downloads/windows/ and enable Add Python to PATH.
:done
pause
