# Local DEV sandbox deploy of one app, same steps as CI, using YOUR `snow` connection (SSO).
# OneDrive-safe: copies the app to %TEMP% first, so synced/locked files don't break the upload.
#
# Usage:  .\scripts\deploy_local.ps1 -App test_app
#         .\scripts\deploy_local.ps1 -App test_app -Schema APPS_SANDBOX_NS -Connection dev
param(
    [Parameter(Mandatory)] [string]$App,
    [string]$Db = "DEV_STREAMLIT_DB",
    [string]$Schema = "APPS",
    [string]$Wh = "STREAMLIT_NONPROD_WH",
    [string]$Role = "STREAMLIT_DEPLOY_NONPROD",
    [string]$Connection = ""
)
$ErrorActionPreference = "Stop"
if ($Db -notlike "DEV_*") { throw "deploy_local.ps1 only targets DEV databases. TEST/PROD deploy through GitHub Actions." }

$root = Split-Path $PSScriptRoot -Parent
$src = Join-Path $root "apps\$App"
if (-not (Test-Path $src)) { throw "apps\$App not found" }

$work = Join-Path $env:TEMP "sis_deploy_$App"
if (Test-Path $work) { Remove-Item $work -Recurse -Force }
Copy-Item $src $work -Recurse

$env:SF_DB = $Db; $env:SF_SCHEMA = $Schema; $env:SF_WH = $Wh
$env:APP_NAME = ($App.ToUpper() -replace '-', '_')
$conn = @(); if ($Connection) { $conn = @("-c", $Connection) }

snow sql @conn --role $Role --warehouse $Wh -q "CREATE SCHEMA IF NOT EXISTS $Db.$Schema"
foreach ($f in Get-ChildItem "$work\sql\*.sql" -ErrorAction SilentlyContinue | Sort-Object Name) {
    Write-Host "== $($f.Name)"
    snow sql @conn --role $Role --warehouse $Wh -D "db=$Db" -D "schema=$Schema" -f $f.FullName
    if ($LASTEXITCODE) { throw "Failed: $($f.Name)" }
}
Push-Location $work
try { snow streamlit deploy --replace --open @conn --role $Role } finally { Pop-Location }
