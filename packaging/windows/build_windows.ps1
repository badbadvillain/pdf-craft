<#
  Builds dist-exe\pdf-craft\pdf-craft.exe (with Poppler bundled) and a zip of it.

  Run from anywhere on Windows (PowerShell, Python 3.11-3.13 on PATH):
      powershell -ExecutionPolicy Bypass -File packaging\windows\build_windows.ps1

  Offline Poppler: pass -PopplerZip path\to\Release-*.zip
  Skip Poppler:    pass -SkipPoppler (PDF conversion then needs Poppler on PATH)
#>
param(
    [string]$PopplerZip = "",
    [switch]$SkipPoppler
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $Root

$Venv = Join-Path $Root ".build-venv"
$Python = Join-Path $Venv "Scripts\python.exe"
$Dist = Join-Path $Root "dist-exe"
$App = Join-Path $Dist "pdf-craft"

function Invoke-Checked {
    param([string]$Exe, [string[]]$Arguments)
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Exe failed with exit code $LASTEXITCODE" }
}

if (-not (Test-Path $Python)) {
    Invoke-Checked "python" @("-m", "venv", $Venv)
}
Invoke-Checked $Python @("-m", "pip", "install", "--upgrade", "pip")
Invoke-Checked $Python @("-m", "pip", "install", ".", "pyinstaller")

if (Test-Path $Dist) { Remove-Item -Recurse -Force $Dist }
Invoke-Checked $Python @(
    "-m", "PyInstaller", "--noconfirm", "--clean",
    "--distpath", $Dist,
    "--workpath", (Join-Path $Root "build-exe"),
    (Join-Path $Root "packaging\windows\pdf-craft.spec")
)

if (-not $SkipPoppler) {
    $Work = Join-Path $Root "build-exe\poppler-download"
    New-Item -ItemType Directory -Force -Path $Work | Out-Null
    if ($PopplerZip -eq "") {
        $release = Invoke-RestMethod "https://api.github.com/repos/oschwartz10612/poppler-windows/releases/latest"
        $asset = $release.assets | Where-Object { $_.name -like "Release-*.zip" } | Select-Object -First 1
        if (-not $asset) { throw "No Poppler release zip found" }
        $PopplerZip = Join-Path $Work $asset.name
        Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $PopplerZip
    }
    $Extracted = Join-Path $Work "extracted"
    if (Test-Path $Extracted) { Remove-Item -Recurse -Force $Extracted }
    Expand-Archive -Path $PopplerZip -DestinationPath $Extracted
    # The zip holds one top-level folder (poppler-<version>) with Library\bin inside.
    $Inner = Get-ChildItem $Extracted -Directory | Select-Object -First 1
    if (-not $Inner) { throw "Unexpected Poppler archive layout" }
    Copy-Item -Recurse -Force $Inner.FullName (Join-Path $App "poppler")
    if (-not (Test-Path (Join-Path $App "poppler\Library\bin\pdfinfo.exe"))) {
        throw "pdfinfo.exe missing from the bundled Poppler"
    }
}

Copy-Item (Join-Path $Root ".env.template") (Join-Path $App ".env.template")
Copy-Item (Join-Path $Root "packaging\windows\README.md") (Join-Path $App "README.md")

# Smoke check: the program must start and print its help.
Invoke-Checked (Join-Path $App "pdf-craft.exe") @("--help")

$Zip = Join-Path $Dist "pdf-craft-windows-x64.zip"
Compress-Archive -Path $App -DestinationPath $Zip -Force
Write-Host "Built: $App\pdf-craft.exe"
Write-Host "Zip:   $Zip"
