# Requer execução como Administrador
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Warning "Por favor, execute este script como Administrador!"
    exit
}

Write-Host "=== INSTALADOR AUTOMÁTICO PARA WINDOWS ===" -ForegroundColor Green

# 1. INSTALANDO TAILSCALE
Write-Host "`n[1/3] Instalando Tailscale..." -ForegroundColor Yellow
if (-not (Get-Command tailscale -ErrorAction SilentlyContinue)) {
    winget install Tailscale.Tailscale --accept-source-agreements --accept-package-agreements
} else {
    Write-Host "Tailscale já está instalado." -ForegroundColor Green
}

# 2. BAIXANDO E CONFIGURANDO MEDIAMTX
Write-Host "`n[2/3] Baixando e configurando MediaMTX..." -ForegroundColor Yellow
$MediaMtxDir = "C:\MediaMTX"
if (-not (Test-Path $MediaMtxDir)) { New-Item -ItemType Directory -Path $MediaMtxDir | Out-Null }

$DownloadUrl = "https://github.com/bluenviron/mediamtx/releases/latest/download/mediamtx_v1.9.3_windows_amd64.zip"
$ZipPath = "$env:TEMP\mediamtx.zip"

Invoke-WebRequest -Uri $DownloadUrl -OutFile $ZipPath
Expand-Archive -Path $ZipPath -DestinationPath $MediaMtxDir -Force
Remove-Item $ZipPath

Write-Host "MediaMTX instalado em: $MediaMtxDir" -ForegroundColor Green

# 3. AMBIENTE PYTHON E DEPENDÊNCIAS
Write-Host "`n[3/3] Configurando ambiente virtual Python..." -ForegroundColor Yellow
if (-not (Test-Path "venv")) {
    python -m venv venv
}

.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\pip.exe install pyTelegramBotAPI obs-websocket-py

Write-Host "`n==================================================" -ForegroundColor Green
Write-Host "      INSTALAÇÃO CONCLUÍDA COM SUCESSO!           " -ForegroundColor Green
Write-Host "=================================================="
Write-Host "1. Para rodar o MediaMTX: C:\MediaMTX\mediamtx.exe"
Write-Host "2. Para rodar o Bot Python: .\venv\Scripts\python.exe IRLManager.py"
Write-Host "=================================================="