@echo off
REM Inicia el sistema de La Celeste en Windows.
REM La primera vez instala lo necesario (requiere Python instalado desde python.org).
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Instalando por primera vez, puede tardar un minuto...
    python -m venv .venv || (echo Falta instalar Python desde python.org & pause & exit /b 1)
    .venv\Scripts\python.exe -m pip install -q -r requirements.txt
)

REM Copia de seguridad diaria de la base (carpeta backups, guarda los ultimos 30 dias)
.venv\Scripts\python.exe -c "import shutil,os,glob,datetime as d; os.makedirs('backups',exist_ok=True); f='lavanderia.db'; os.path.exists(f) and shutil.copy2(f,'backups/lavanderia-'+d.date.today().isoformat()+'.db'); [os.remove(x) for x in sorted(glob.glob('backups/*.db'))[:-30]]"

start "" http://localhost:5000
.venv\Scripts\python.exe app.py
