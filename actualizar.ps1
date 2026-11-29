# Actualiza La Celeste a la ultima version publicada en GitHub.
# Antes guarda una copia de los datos. Se puede ejecutar:
#   - con doble clic en actualizar.bat (en la PC del negocio)
#   - por SSH:  powershell -NoProfile -ExecutionPolicy Bypass -File C:\LaCeleste\actualizar.ps1
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'   # la barra de progreso hace muy lenta la descarga
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
$url = 'https://github.com/Mateito341/Lavanderia/archive/refs/heads/main.zip'

Write-Host ''
Write-Host '=== Actualizando La Celeste ===' -ForegroundColor Cyan
if (-not (Test-Path '.venv\Scripts\python.exe')) {
    throw 'El sistema no esta instalado en esta carpeta. Ejecuta instalar.bat primero.'
}

# 1. Copia de los datos antes de tocar nada
& .venv\Scripts\python.exe respaldo.py antes-de-actualizar
if ($LASTEXITCODE -ne 0) { throw 'No se pudo hacer la copia de los datos. No se actualizo nada.' }

$tmp = Join-Path $env:TEMP ('laceleste-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
    # 2. Descargar la ultima version
    Write-Host 'Descargando la ultima version...'
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $zip = Join-Path $tmp 'main.zip'
    Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing
    Expand-Archive -Path $zip -DestinationPath $tmp
    $src = Get-ChildItem -Path $tmp -Directory | Select-Object -First 1
    if (-not $src -or -not (Test-Path (Join-Path $src.FullName 'app.py'))) {
        throw 'La descarga no tiene el formato esperado. No se cambio nada.'
    }

    # 3. Cerrar el sistema si esta abierto (al tocar el icono arranca la version nueva)
    $procesos = @(Get-CimInstance Win32_Process -Filter "Name = 'pythonw.exe' OR Name = 'python.exe'" |
        Where-Object { $_.CommandLine -and $_.CommandLine -like '*servidor.py*' -and $_.CommandLine -like "*$dir*" })
    foreach ($p in $procesos) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }
    if ($procesos.Count -gt 0) {
        Write-Host 'Se cerro el sistema para actualizarlo.'
        Start-Sleep -Seconds 2
    }

    # 4. Copiar los archivos nuevos (la base, las copias y la configuracion no vienen en la descarga)
    robocopy $src.FullName $dir /E /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Fallo la copia de archivos (codigo $LASTEXITCODE)." }

    # 5. Dependencias nuevas, si las hay
    Write-Host 'Instalando dependencias...'
    & .venv\Scripts\python.exe -m pip install -r requirements.txt --quiet --disable-pip-version-check
    if ($LASTEXITCODE -ne 0) { throw 'Fallo la instalacion de dependencias (revisar la conexion a internet).' }
} finally {
    Remove-Item -Path $tmp -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host ''
Write-Host 'Listo: La Celeste quedo actualizada.' -ForegroundColor Green
Write-Host 'Para usarlo, toca el icono La Celeste del escritorio.'
exit 0
