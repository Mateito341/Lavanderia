@echo off
REM Instala La Celeste: dependencias, acceso directo en el escritorio y arranque automatico.
REM Se ejecuta una sola vez (o de nuevo despues de actualizar el sistema).
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalar.ps1"
if errorlevel 1 (
    echo.
    echo Hubo un problema durante la instalacion. Lee el mensaje de arriba.
)
echo.
pause
