@echo off
cd /d "%~dp0"
if exist "%~dp0dist\LifeOS-v0.8.1.exe" (
  start "" "%~dp0dist\LifeOS-v0.8.1.exe"
  exit /b
)
set "PYTHONPATH=%~dp0.buildtools;%PYTHONPATH%"
if exist "%USERPROFILE%\miniconda3\pythonw.exe" (
  start "" "%USERPROFILE%\miniconda3\pythonw.exe" "%~dp0lifeos.py"
) else (
  start "" pythonw.exe "%~dp0lifeos.py"
)

