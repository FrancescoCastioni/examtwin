@echo off
rem Double-click to start examtwin: it starts the local server and opens the page in your browser.
rem Keep this window open while you use examtwin; close it to stop.
cd /d "%~dp0"
rem "works" = it runs (3.10 or newer), not just exists: the Microsoft Store placeholder "python" is skipped
py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul
if not errorlevel 1 goto withpy
python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul
if not errorlevel 1 goto withpython
echo Python is not installed. Get Python 3.10 or newer from https://www.python.org/downloads/
echo and tick "Add python.exe to PATH" during the install, then double-click this file again.
goto end
:withpy
py -3 serve.py --open
goto end
:withpython
python serve.py --open
:end
pause
