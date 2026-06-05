$ErrorActionPreference = "SilentlyContinue"

Write-Host "Clearing current PowerShell session history..."
Clear-History

Write-Host "Clearing PSReadLine saved history..."

$HistoryPaths = @(
    (Join-Path $env:APPDATA "Microsoft\Windows\PowerShell\PSReadLine\ConsoleHost_history.txt"),
    (Join-Path $env:APPDATA "Microsoft\Windows\PowerShell\PSReadLine\Visual Studio Code Host_history.txt")
)

foreach ($HistoryPath in $HistoryPaths) {
    if (Test-Path $HistoryPath) {
        Clear-Content $HistoryPath
        Write-Host "Cleared: $HistoryPath"
    }
}

Write-Host "Removing alternative PSReadLine history files..."

$PSReadLineDir = Join-Path $env:APPDATA "Microsoft\Windows\PowerShell\PSReadLine"

if (Test-Path $PSReadLineDir) {
    Get-ChildItem $PSReadLineDir -Filter "*_history.txt" | ForEach-Object {
        Clear-Content $_.FullName
        Write-Host "Cleared: $($_.FullName)"
    }
}

Write-Host "Done. Close and reopen PowerShell to fully reset visible history."