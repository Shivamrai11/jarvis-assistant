@echo off
cd /d "%~dp0"
powershell -NoProfile -Command "$d=(Get-Location).Path; $s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'Jarvis.lnk')); $s.TargetPath=(Join-Path $d 'start_app.bat'); $s.WorkingDirectory=$d; $s.IconLocation=(Join-Path $d 'web\jarvis.ico'); $s.WindowStyle=7; $s.Save()"
if errorlevel 1 (echo Could not create the desktop shortcut.) else (echo Desktop shortcut "Jarvis" created.)
