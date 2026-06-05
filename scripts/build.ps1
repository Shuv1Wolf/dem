$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir

$AppDir = Join-Path $ProjectRoot "app"
$VenvDir = Join-Path $ProjectRoot ".venv"
$PythonExe = Join-Path $VenvDir "Scripts\python.exe"
$PyInstallerExe = Join-Path $VenvDir "Scripts\pyinstaller.exe"
$MainFile = Join-Path $AppDir "main.py"
$ResourcesDir = Join-Path $ProjectRoot "resources"
$IconFile = Join-Path $ResourcesDir "Icon.ico"

$AppName = "ToysStore2026PUApp"

Write-Host "Project root: $ProjectRoot"
Write-Host "App dir:      $AppDir"
Write-Host "Venv dir:     $VenvDir"

if (-not (Test-Path $AppDir)) {
    throw "Folder app was not found: $AppDir"
}

if (-not (Test-Path $MainFile)) {
    throw "main.py was not found: $MainFile"
}

if (-not (Test-Path $ResourcesDir)) {
    throw "Folder resources was not found: $ResourcesDir"
}

if (-not (Test-Path $VenvDir)) {
    Write-Host "Creating virtual environment..."
    python -m venv $VenvDir
}

if (-not (Test-Path $PythonExe)) {
    throw "Python in venv was not found: $PythonExe"
}

Write-Host "Upgrading pip..."
& $PythonExe -m pip install --upgrade pip

$RequirementsFileRoot = Join-Path $ProjectRoot "requirements.txt"
$RequirementsFileApp = Join-Path $AppDir "requirements.txt"

if (Test-Path $RequirementsFileRoot) {
    Write-Host "Installing requirements from root..."
    & $PythonExe -m pip install -r $RequirementsFileRoot
}
elseif (Test-Path $RequirementsFileApp) {
    Write-Host "Installing requirements from app..."
    & $PythonExe -m pip install -r $RequirementsFileApp
}
else {
    Write-Host "requirements.txt was not found. Installing base packages..."
    & $PythonExe -m pip install PyQt6 mysql-connector-python pyinstaller Pillow
}

if (-not (Test-Path $PyInstallerExe)) {
    Write-Host "Installing pyinstaller..."
    & $PythonExe -m pip install pyinstaller
}

Write-Host "Cleaning previous build files..."

$BuildDir = Join-Path $AppDir "build"
$DistDir = Join-Path $AppDir "dist"
$SpecFile = Join-Path $AppDir "$AppName.spec"

if (Test-Path $BuildDir) {
    Remove-Item $BuildDir -Recurse -Force
}

if (Test-Path $DistDir) {
    Remove-Item $DistDir -Recurse -Force
}

if (Test-Path $SpecFile) {
    Remove-Item $SpecFile -Force
}

$AddData = "$ResourcesDir;resources"

$PyInstallerArgs = @(
    "--noconfirm",
    "--windowed",
    "--onefile",
    "--name", $AppName,
    "--add-data", $AddData,
    "--collect-all", "mysql.connector"
)

if (Test-Path $IconFile) {
    $PyInstallerArgs += @("--icon", $IconFile)
}

$PyInstallerArgs += $MainFile

Write-Host "Building exe..."

Push-Location $AppDir

try {
    & $PyInstallerExe @PyInstallerArgs
}
finally {
    Pop-Location
}

$ExeFile = Join-Path $DistDir "$AppName.exe"

if (-not (Test-Path $ExeFile)) {
    throw "Build failed. Exe was not created: $ExeFile"
}

Write-Host ""
Write-Host "Build completed successfully."
Write-Host "EXE: $ExeFile"