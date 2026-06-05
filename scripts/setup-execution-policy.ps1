$ErrorActionPreference = "Stop"

Write-Host "Current ExecutionPolicy:"
Get-ExecutionPolicy -List

Write-Host ""
Write-Host "Setting ExecutionPolicy for CurrentUser to RemoteSigned..."

try {
    Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned -Force

    Write-Host ""
    Write-Host "ExecutionPolicy was updated successfully."
    Write-Host ""
    Write-Host "Updated ExecutionPolicy:"
    Get-ExecutionPolicy -List
}
catch {
    Write-Host ""
    Write-Host "Failed to update ExecutionPolicy."
    Write-Host $_.Exception.Message
    exit 1
}