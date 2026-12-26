@echo off
cd /d "%~dp0"
if not exist venv\Scripts\python.exe py -3.13 -m venv venv
if not exist venv\Scripts\python.exe goto nopython
venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
if not exist .env copy .env.example .env
call create_shortcut.bat
echo.
echo Done. Put your Groq key in .env, then open Jarvis from the desktop.
pause
exit /b
:nopython
echo Python 3.13 is needed. Run: winget install Python.Python.3.13
pause
exit /b 1
:failed
echo Installation failed. Read the error above.
pause
exit /b 1
