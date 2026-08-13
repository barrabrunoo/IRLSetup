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

# 2. BAIXANDO E CONFIGURANDO MEDIAMTX (COM API ATIVADA)
Write-Host "`n[2/3] Baixando e configurando MediaMTX..." -ForegroundColor Yellow
$MediaMtxDir = "C:\MediaMTX"
$ConfigFile = "$MediaMtxDir\mediamtx.yml"

if (-not (Test-Path $MediaMtxDir)) { New-Item -ItemType Directory -Path $MediaMtxDir | Out-Null }

$DownloadUrl = "https://github.com/bluenviron/mediamtx/releases/latest/download/mediamtx_v1.9.3_windows_amd64.zip"
$ZipPath = "$env:TEMP\mediamtx.zip"

Invoke-WebRequest -Uri $DownloadUrl -OutFile $ZipPath
Expand-Archive -Path $ZipPath -DestinationPath $MediaMtxDir -Force
Remove-Item $ZipPath

Write-Host "⚙️ Configurando API do MediaMTX no arquivo mediamtx.yml..." -ForegroundColor Yellow

# Gera o arquivo mediamtx.yml executando rapidamente o binário caso não exista
if (-not (Test-Path $ConfigFile)) {
    $process = Start-Process -FilePath "$MediaMtxDir\mediamtx.exe" -PassThru -NoNewWindow
    Start-Sleep -Seconds 2
    Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
}

# Injeta/Corrige a configuração da API para acesso local ao bitrate
if (Test-Path $ConfigFile) {
    $content = Get-Content $ConfigFile -Raw
    
    # Configura 'api: yes'
    if ($content -match "(?m)^api:") {
        $content = $content -replace "(?m)^api:.*", "api: yes"
    } else {
        $content += "`napi: yes"
    }

    # Configura 'apiAddress: 127.0.0.1:9997'
    if ($content -match "(?m)^apiAddress:") {
        $content = $content -replace "(?m)^apiAddress:.*", "apiAddress: 127.0.0.1:9997"
    } else {
        $content += "`napiAddress: 127.0.0.1:9997"
    }

    Set-Content -Path $ConfigFile -Value $content -Encoding utf8
}

Write-Host "✅ MediaMTX instalado em: $MediaMtxDir (API ativada em 127.0.0.1:9997)" -ForegroundColor Green

# 3. AMBIENTE PYTHON E DEPENDÊNCIAS
Write-Host "`n[3/3] Configurando ambiente virtual Python..." -ForegroundColor Yellow
if (-not (Test-Path "venv")) {
    python -m venv venv
}

.\venv\Scripts\python.exe -m pip install --upgrade pip
# Incluído 'requests' para consumo da API do MediaMTX
.\venv\Scripts\pip.exe install pyTelegramBotAPI obs-websocket-py requests

Write-Host "`n==================================================" -ForegroundColor Green
Write-Host "      INSTALAÇÃO CONCLUÍDA COM SUCESSO!           " -ForegroundColor Green
Write-Host "=================================================="
Write-Host "1. Para rodar o MediaMTX: C:\MediaMTX\mediamtx.exe"
Write-Host "2. Para rodar o Bot Python: .\venv\Scripts\python.exe IRLManager.py"
Write-Host "=================================================="