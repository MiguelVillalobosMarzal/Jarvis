@echo off
rem Arranca Jarvis en modo voz con doble clic (sin abrir VSCode ni activar el venv).
rem Para el modo texto, usar iniciar_jarvis_texto.bat
chcp 65001 > nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0.."

if not exist "venv\Scripts\python.exe" (
    echo No encuentro el entorno virtual "venv" en la carpeta del proyecto.
    pause
    exit /b 1
)

echo Arrancando Jarvis...
"venv\Scripts\python.exe" jarvis.py %*
pause
