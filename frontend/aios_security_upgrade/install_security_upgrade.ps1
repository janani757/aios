$ErrorActionPreference = 'Stop'

Write-Host ''
Write-Host '============================================================' -ForegroundColor Cyan
Write-Host ' AUTONOMOUS ENTERPRISE AIOS - SECURITY UPGRADE INSTALLER' -ForegroundColor Cyan
Write-Host '============================================================' -ForegroundColor Cyan
Write-Host ''

$Root = (Get-Location).Path
$Source = Join-Path $Root 'aios_security_upgrade'
$Backend = Join-Path $Root 'backend'
$Frontend = Join-Path $Root 'frontend'

if (!(Test-Path $Backend)) {
    throw "backend folder not found. Run this script from the project root: autonomous-enterprise-aios"
}

if (!(Test-Path $Frontend)) {
    throw "frontend folder not found. Run this script from the project root: autonomous-enterprise-aios"
}

if (!(Test-Path $Source)) {
    throw "aios_security_upgrade folder not found. Extract the upgrade package into the project root first."
}

# ------------------------------------------------------------
# BACKUP
# ------------------------------------------------------------
$Backup = Join-Path $Root ("aios_security_backup_" + (Get-Date -Format 'yyyyMMdd_HHmmss'))
New-Item -ItemType Directory -Path $Backup -Force | Out-Null

foreach ($file in @(
    'backend\app.py',
    'frontend\src\App.js',
    'frontend\src\services\api.js'
)) {
    $src = Join-Path $Root $file
    if (Test-Path $src) {
        $dest = Join-Path $Backup $file
        New-Item -ItemType Directory -Path (Split-Path $dest) -Force | Out-Null
        Copy-Item $src $dest -Force
    }
}

Write-Host "Backup created: $Backup" -ForegroundColor Green

# ------------------------------------------------------------
# DEPENDENCIES
# ------------------------------------------------------------
Write-Host 'Installing security dependencies...' -ForegroundColor Yellow
python -m pip install PyJWT cryptography Werkzeug | Out-Host

# ------------------------------------------------------------
# BACKEND FILES
# ------------------------------------------------------------
$backendFiles = @(
    'services\auth_service.py',
    'services\incident_store.py',
    'security\auth.py',
    'routes\auth.py',
    'routes\incidents.py'
)

foreach ($file in $backendFiles) {
    $src = Join-Path $Source ('backend\' + $file)
    $dest = Join-Path $Backend $file
    New-Item -ItemType Directory -Path (Split-Path $dest) -Force | Out-Null
    Copy-Item $src $dest -Force
}

# ------------------------------------------------------------
# FRONTEND FILES
# ------------------------------------------------------------
$frontendFiles = @(
    'components\AuthScreen.jsx',
    'auth.css',
    'services\api.js',
    'App.js'
)

foreach ($file in $frontendFiles) {
    $src = Join-Path $Source ('frontend\src\' + $file)
    $dest = Join-Path $Frontend ('src\' + $file)
    New-Item -ItemType Directory -Path (Split-Path $dest) -Force | Out-Null
    Copy-Item $src $dest -Force
}

# ------------------------------------------------------------
# PATCH APP.PY
# ------------------------------------------------------------
$appPath = Join-Path $Backend 'app.py'
$appText = Get-Content $appPath -Raw

if ($appText -notmatch 'from security\.auth import authenticate_request') {
    $marker = 'from flask import Flask'
    if ($appText -match [regex]::Escape($marker)) {
        $appText = $appText -replace [regex]::Escape($marker), "from flask import Flask`r`nfrom security.auth import authenticate_request"
    } else {
        $appText = "from security.auth import authenticate_request`r`n" + $appText
    }
}

if ($appText -notmatch 'from routes\.auth import auth_bp') {
    $appText = "from routes.auth import auth_bp`r`n" + $appText
}

if ($appText -notmatch 'app\.register_blueprint\(auth_bp\)') {
    $appText = $appText -replace 'app\s*=\s*Flask\([^\)]*\)', '$0`r`napp.secret_key = os.getenv("SECRET_KEY", "change-this-in-production")`r`napp.register_blueprint(auth_bp)'
}

if ($appText -notmatch 'def aios_security_gate\(') {
    $gate = @'

@app.before_request
def aios_security_gate():
    return authenticate_request()
'@

    $routeMarker = '@app.route'
    if ($appText.Contains($routeMarker)) {
        $index = $appText.IndexOf($routeMarker)
        $appText = $appText.Insert($index, $gate + "`r`n")
    } else {
        $appText += $gate
    }
}

Set-Content -Path $appPath -Value $appText -Encoding UTF8

# ------------------------------------------------------------
# ENV EXAMPLE
# ------------------------------------------------------------
$envExample = @'
SECRET_KEY=change-this-to-a-long-random-secret
JWT_SECRET=change-this-to-a-different-long-random-secret
AIOS_DATA_KEY=
MAP_ACCESS_PASSWORD=AIOS-MAP-DEMO
AIOS_SSL_CERT=
AIOS_SSL_KEY=
REACT_APP_API_URL=http://127.0.0.1:5000
'@

Set-Content -Path (Join-Path $Backend '.env.example') -Value $envExample -Encoding UTF8

Write-Host ''
Write-Host 'SECURITY UPGRADE INSTALLED.' -ForegroundColor Green
Write-Host ''
Write-Host 'Next:' -ForegroundColor Cyan
Write-Host '  1. Create backend\.env from backend\.env.example'
Write-Host '  2. Change SECRET_KEY and JWT_SECRET'
Write-Host '  3. Start backend:  cd backend ; python app.py'
Write-Host '  4. Start frontend: cd frontend ; npm start'
Write-Host '  5. Open http://localhost:3000'
Write-Host ''
Write-Host "Backup: $Backup" -ForegroundColor Yellow
