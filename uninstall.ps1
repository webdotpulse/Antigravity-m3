# Antigravity M3 Uninstaller for Windows (Google Antigravity Native Plugin)
# Pure ASCII PowerShell script for PowerShell 5.1 and pwsh.

$ErrorActionPreference = "Stop"

$PluginDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\antigravity-m3"

Write-Host "=> Uninstalling Antigravity M3..." -ForegroundColor Yellow

if (-not (Test-Path -LiteralPath $PluginDir)) {
    Write-Host "   Nothing to remove. Antigravity M3 is not installed at $PluginDir." -ForegroundColor Gray
    exit 0
}

$existing = Get-Item -LiteralPath $PluginDir -Force
if ($existing.Attributes -band [IO.FileAttributes]::ReparsePoint) {
    # Remove symlink/junction directly without recursing into the linked target checkout
    Remove-Item -LiteralPath $PluginDir -Force
} else {
    Remove-Item -LiteralPath $PluginDir -Recurse -Force
}

Write-Host "   Removed: $PluginDir" -ForegroundColor Gray
Write-Host "[+] Antigravity M3 uninstalled." -ForegroundColor Green
