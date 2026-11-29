@echo off
REM Actualiza La Celeste a la ultima version de GitHub (antes guarda una copia de los datos).
REM Todo en una linea: este archivo se reemplaza durante la actualizacion.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0actualizar.ps1" & echo. & pause & exit /b
