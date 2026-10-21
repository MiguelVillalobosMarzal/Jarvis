@echo off
chcp 65001 > nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"

if exist "venv\Scripts\python.exe" (
    set "PYTHON=venv\Scripts\python.exe"
) else if exist "venv\bin\python.exe" (
    set "PYTHON=venv\bin\python.exe"
) else (
    echo No encuentro el entorno virtual "venv" en esta carpeta.
    pause
    exit /b 1
)

echo Arrancando Jarvis...
"%PYTHON%" chat_voz.py
pause
