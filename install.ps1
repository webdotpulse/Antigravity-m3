# Antigravity M3 Installer for Windows (Google Antigravity Native Plugin)
# Pure ASCII PowerShell installation script for PowerShell 5.1 and pwsh.

[CmdletBinding()]
param(
    [switch]$Link
)

$ErrorActionPreference = "Stop"

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "|   Antigravity M3 - Installer             |" -ForegroundColor Cyan
Write-Host "|   Google Antigravity Native Plugin       |" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

$PluginDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\antigravity-m3"
$RepoUrl = "https://github.com/webdotpulse/material-design-3-ui-skill"
$RepoTag = if ($env:AGY_M3_TAG) { $env:AGY_M3_TAG } else { 'v2.0.0' }

$LocalRoot = $null
if ($PSScriptRoot -and (Test-Path (Join-Path $PSScriptRoot 'plugin.json')) -and (Test-Path (Join-Path $PSScriptRoot 'skills\m3')) -and (-not $env:AGY_M3_TAG)) {
    $LocalRoot = $PSScriptRoot
}

$TempDir = Join-Path $env:TEMP ("antigravity-m3-install-" + [guid]::NewGuid().ToString("N"))

try {
    if ($null -ne $LocalRoot) {
        $SourceRoot = $LocalRoot
        Write-Host "=> Installing from local checkout: $SourceRoot" -ForegroundColor Yellow
    } else {
        if ($Link) {
            throw "-Link requires running from a local plugin checkout."
        }
        $gitCmd = Get-Command git -ErrorAction SilentlyContinue
        if ($null -eq $gitCmd) {
            throw "Git is required for remote installation."
        }
        Write-Host ">> Downloading Antigravity M3 ($RepoTag)..." -ForegroundColor Yellow
        & git clone --depth 1 --branch $RepoTag $RepoUrl $TempDir
        if ($LASTEXITCODE -ne 0) {
            throw "git clone failed with exit code $LASTEXITCODE."
        }
        $SourceRoot = $TempDir
    }

    $PluginParent = Split-Path -Parent $PluginDir
    New-Item -ItemType Directory -Force -Path $PluginParent | Out-Null

    if ($Link) {
        if (Test-Path -LiteralPath $PluginDir) {
            Remove-Item -LiteralPath $PluginDir -Recurse -Force
        }
        try {
            New-Item -ItemType SymbolicLink -Path $PluginDir -Target $SourceRoot -Force | Out-Null
            Write-Host "=> Linked plugin checkout: $PluginDir -> $SourceRoot" -ForegroundColor Yellow
        } catch {
            throw "Could not create symbolic link at '$PluginDir'. Enable Windows Developer Mode or run without -Link. $($_.Exception.Message)"
        }
    } else {
        if (Test-Path -LiteralPath $PluginDir) {
            $existing = Get-Item -LiteralPath $PluginDir -Force
            if ($existing.Attributes -band [IO.FileAttributes]::ReparsePoint) {
                Remove-Item -LiteralPath $PluginDir -Force
            }
        }
        New-Item -ItemType Directory -Force -Path $PluginDir | Out-Null

        Write-Host "=> Installing plugin manifest, assets, rules, skills, subagents, and scripts..." -ForegroundColor Yellow
        foreach ($fileName in @('plugin.json', 'README.md', 'LICENSE')) {
            $srcFile = Join-Path $SourceRoot $fileName
            if (Test-Path -LiteralPath $srcFile) {
                Copy-Item -Force -LiteralPath $srcFile -Destination (Join-Path $PluginDir $fileName)
            }
        }

        foreach ($subdir in @('assets', 'rules', 'skills', 'agents', 'scripts')) {
            $srcSub = Join-Path $SourceRoot $subdir
            if (Test-Path -LiteralPath $srcSub) {
                $dstSub = Join-Path $PluginDir $subdir
                if (Test-Path -LiteralPath $dstSub) {
                    Remove-Item -LiteralPath $dstSub -Recurse -Force
                }
                New-Item -ItemType Directory -Force -Path $dstSub | Out-Null
                Copy-Item -Recurse -Force (Join-Path $srcSub '*') $dstSub
            }
        }
    }

    $cliCmd = Join-Path $PluginDir 'scripts\agy-m3.cmd'
    if (Test-Path -LiteralPath $cliCmd) {
        $hasPy = (Get-Command py -ErrorAction SilentlyContinue) -or (Get-Command python3 -ErrorAction SilentlyContinue) -or (Get-Command python -ErrorAction SilentlyContinue)
        if ($hasPy) {
            Write-Host "=> Verifying zero-dependency Python runtime (agy-m3 doctor)..." -ForegroundColor Yellow
            & $cliCmd doctor
            if ($LASTEXITCODE -ne 0) {
                throw "agy-m3 doctor failed with exit code $LASTEXITCODE."
            }
        }
    }

    $agyCmd = Get-Command agy -ErrorAction SilentlyContinue
    if ($null -ne $agyCmd) {
        Write-Host "=> Validating installed plugin with agy CLI..." -ForegroundColor Yellow
        & agy plugin validate $PluginDir
        if ($LASTEXITCODE -ne 0) {
            throw "agy plugin validate failed with exit code $LASTEXITCODE."
        }
    }
} catch {
    Write-Host ""
    Write-Host "[x] Installation failed: $($_.Exception.Message)" -ForegroundColor Red
    throw
} finally {
    if (Test-Path -LiteralPath $TempDir) {
        Remove-Item -LiteralPath $TempDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}

Write-Host ""
Write-Host "[+] Antigravity M3 installed successfully!" -ForegroundColor Green
Write-Host "    Plugin path: $PluginDir" -ForegroundColor Gray
Write-Host "    Manage in Antigravity: customization://antigravity-m3" -ForegroundColor Cyan
Write-Host ""
Write-Host "Usage in Google Antigravity:" -ForegroundColor White
Write-Host "    /m3, /m3 design, /m3 audit, /m3 tokens, /m3 adaptive, /m3 handoff, /m3 migrate" -ForegroundColor Gray
