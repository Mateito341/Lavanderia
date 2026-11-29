# Instalador de La Celeste para Windows. Se ejecuta desde instalar.bat.
$ErrorActionPreference = 'Stop'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
Write-Host ''
Write-Host '=== Instalando La Celeste ===' -ForegroundColor Cyan
Write-Host "Carpeta: $dir"

function Find-Python {
    foreach ($c in @('py', 'python')) {
        $cmd = Get-Command $c -ErrorAction SilentlyContinue
        # El "python" de WindowsApps es un atajo a la Microsoft Store: no sirve
        if ($cmd -and $cmd.Source -notlike '*WindowsApps*') {
            try {
                $ok = & $c -c "import sys; print(sys.version_info >= (3, 10))" 2>$null
                if ($ok -eq 'True') { return $c }
            } catch {}
        }
    }
    return $null
}

# 1. Python
$py = Find-Python
if (-not $py) {
    Write-Host 'No encontre Python. Lo instalo con winget...' -ForegroundColor Yellow
    winget install -e --id Python.Python.3.13 --scope user --accept-package-agreements --accept-source-agreements
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'User') + ';' + [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $py = Find-Python
    if (-not $py) {
        throw 'No se pudo instalar Python. Instalalo desde python.org (marcando "Add python.exe to PATH") y volve a ejecutar instalar.bat'
    }
}
Write-Host "Python OK ($py)"

# 2. Entorno y dependencias
if (-not (Test-Path '.venv\Scripts\python.exe')) {
    Write-Host 'Creando entorno...'
    & $py -m venv .venv
}
Write-Host 'Instalando dependencias (puede tardar un minuto)...'
& .venv\Scripts\python.exe -m pip install --upgrade pip --quiet --disable-pip-version-check
& .venv\Scripts\python.exe -m pip install -r requirements.txt --quiet --disable-pip-version-check
if ($LASTEXITCODE -ne 0) { throw 'Fallo la instalacion de dependencias (revisar la conexion a internet).' }

# 3. Acceso directo en el escritorio (el sistema arranca solo al tocarlo)
$ws = New-Object -ComObject WScript.Shell
function New-Acceso($ruta) {
    $s = $ws.CreateShortcut($ruta)
    $s.TargetPath = Join-Path $dir '.venv\Scripts\pythonw.exe'
    $s.Arguments = '"' + (Join-Path $dir 'abrir.pyw') + '"'
    $s.WorkingDirectory = $dir
    $s.IconLocation = (Join-Path $dir 'static\marca\logo.ico') + ',0'
    $s.Description = 'Sistema de pedidos La Celeste'
    $s.Save()
}
New-Acceso (Join-Path ([Environment]::GetFolderPath('Desktop')) 'La Celeste.lnk')
Write-Host 'Acceso directo creado en el escritorio.'
# Versiones anteriores lo agregaban al inicio de Windows: se quita
$inicio = Join-Path ([Environment]::GetFolderPath('Startup')) 'La Celeste.lnk'
if (Test-Path $inicio) {
    Remove-Item $inicio -Force
    Write-Host 'Se quito el arranque automatico al prender la PC.'
}

# 4. Copia de seguridad: avisar si no hay Google Drive
$drive = $false
foreach ($l in (65..90 | ForEach-Object { [char]$_ })) {
    if ((Test-Path "${l}:\Mi unidad") -or (Test-Path "${l}:\My Drive")) { $drive = $true }
}
if (Test-Path 'configuracion.json') { $drive = $true }
if ($drive) {
    Write-Host 'Google Drive detectado: las copias de seguridad se van a subir solas.' -ForegroundColor Green
} else {
    Write-Host 'AVISO: no encontre Google Drive para escritorio.' -ForegroundColor Yellow
    Write-Host 'Las copias se guardan solo en esta PC (carpeta backups) hasta que lo instales.' -ForegroundColor Yellow
}

Write-Host ''
Write-Host 'Listo. Abriendo La Celeste...' -ForegroundColor Green
Start-Process -FilePath (Join-Path $dir '.venv\Scripts\pythonw.exe') -ArgumentList ('"' + (Join-Path $dir 'abrir.pyw') + '"') -WorkingDirectory $dir
