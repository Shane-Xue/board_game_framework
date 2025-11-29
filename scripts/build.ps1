<#
.SYNOPSIS
    Build script for Board Game Framework on Windows

.DESCRIPTION
    This script builds the Board Game Framework into a standalone executable
    using PyInstaller. It handles dependency checking, environment setup,
    and creates distributable packages.

.PARAMETER Configuration
    Build configuration: Debug, Release (default)

.PARAMETER Platform
    Target platform: x64 (default), x86, arm64

.PARAMETER OutputDir
    Output directory for the built application (default: "dist")

.EXAMPLE
    .\build.ps1
    Build with default settings (Release, x64)

.EXAMPLE
    .\build.ps1 -Configuration Debug -OutputDir "build_debug"
    Build debug version to specific output directory
#>

param(
    [ValidateSet("Debug", "Release")]
    [string]$Configuration = "Release",

    [ValidateSet("x64", "x86", "arm64")]
    [string]$Platform = "x64",

    [string]$OutputDir = "dist"
)

$ErrorActionPreference = "Stop"

# Script information
$ScriptName = "Board Game Framework Build Script"
$Version = "1.0.0"
$AppName = "BoardGameFramework"

Write-Host "=== $ScriptName v$Version ===" -ForegroundColor Green
Write-Host "Configuration: $Configuration" -ForegroundColor Yellow
Write-Host "Platform: $Platform" -ForegroundColor Yellow
Write-Host "Output Directory: $OutputDir" -ForegroundColor Yellow
Write-Host ""

# Check prerequisites
function Test-Prerequisites {
    Write-Host "Checking prerequisites..." -ForegroundColor Cyan

    # Check Python
    try {
        $pythonVersion = python --version 2>&1
        Write-Host "✓ Python: $pythonVersion" -ForegroundColor Green
    }
    catch {
        Write-Host "✗ Python not found. Please install Python 3.8+." -ForegroundColor Red
        exit 1
    }

    # Check pip
    try {
        $pipVersion = pip --version 2>&1
        Write-Host "✓ pip: $pipVersion" -ForegroundColor Green
    }
    catch {
        Write-Host "✗ pip not found. Please install pip." -ForegroundColor Red
        exit 1
    }

    # Check PyInstaller
    try {
        $pyinstallerVersion = pyinstaller --version 2>&1
        Write-Host "✓ PyInstaller: $pyinstallerVersion" -ForegroundColor Green
    }
    catch {
        Write-Host "✗ PyInstaller not found. Installing..." -ForegroundColor Yellow
        pip install pyinstaller
        if ($LASTEXITCODE -ne 0) {
            Write-Host "✗ Failed to install PyInstaller." -ForegroundColor Red
            exit 1
        }
        Write-Host "✓ PyInstaller installed successfully" -ForegroundColor Green
    }

    Write-Host "Prerequisites check completed." -ForegroundColor Green
    Write-Host ""
}

# Setup virtual environment
function Initialize-VirtualEnvironment {
    Write-Host "Setting up virtual environment..." -ForegroundColor Cyan

    $VenvDir = "venv_build"

    if (Test-Path $VenvDir) {
        Write-Host "Removing existing virtual environment..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force $VenvDir
    }

    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv $VenvDir
    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ Failed to create virtual environment." -ForegroundColor Red
        exit 1
    }

    # Activate virtual environment
    $VenvPath = ".\$VenvDir\Scripts\Activate.ps1"
    & $VenvPath

    # Upgrade pip
    Write-Host "Upgrading pip..." -ForegroundColor Yellow
    python -m pip install --upgrade pip

    # Install requirements
    Write-Host "Installing requirements..." -ForegroundColor Yellow
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ Failed to install requirements." -ForegroundColor Red
        exit 1
    }

    # Install additional build dependencies
    Write-Host "Installing build dependencies..." -ForegroundColor Yellow
    pip install pyinstaller==5.13.2
    pip install pillow numpy

    Write-Host "Virtual environment setup completed." -ForegroundColor Green
    Write-Host ""
}

# Prepare build files
function Prepare-BuildFiles {
    Write-Host "Preparing build files..." -ForegroundColor Cyan

    # Create PyInstaller spec file
    $SpecContent = @"
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('assets', 'assets'),
        ('README.md', '.'),
        ('LICENSE', '.'),
    ],
    hiddenimports=[
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'pygame',
        'numpy',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib',
        'scipy',
        'pandas',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='$AppName',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico' if os.path.exists('assets/icon.ico') else None,
)
"@

    $SpecContent | Out-File -FilePath "$AppName.spec" -Encoding UTF8

    # Create assets directory and placeholder files
    if (!(Test-Path "assets")) {
        New-Item -ItemType Directory -Path "assets" -Force
    }

    # Create placeholder icon if it doesn't exist
    if (!(Test-Path "assets/icon.ico")) {
        Write-Host "Creating placeholder icon..." -ForegroundColor Yellow
        # This would create a simple icon - in a real scenario, you'd have a proper icon file
    }

    Write-Host "Build files prepared." -ForegroundColor Green
    Write-Host ""
}

# Build with PyInstaller
function Invoke-PyInstallerBuild {
    Write-Host "Building with PyInstaller..." -ForegroundColor Cyan

    $BuildArgs = @(
        "--clean",
        "--noconfirm",
        "--log-level=INFO"
    )

    if ($Configuration -eq "Debug") {
        $BuildArgs += "--debug=all"
        $BuildArgs += "--console"
    } else {
        $BuildArgs += "--windowed"
    }

    $BuildArgs += "--distpath=$OutputDir"
    $BuildArgs += "--workpath=build"
    $BuildArgs += "$AppName.spec"

    Write-Host "Running PyInstaller with arguments: $($BuildArgs -join ' ')" -ForegroundColor Yellow
    pyinstaller $BuildArgs

    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ PyInstaller build failed." -ForegroundColor Red
        exit 1
    }

    $ExePath = Join-Path $OutputDir "$AppName.exe"
    if (Test-Path $ExePath) {
        $ExeSize = [math]::Round((Get-Item $ExePath).Length / 1MB, 2)
        Write-Host "✓ Build successful! Executable size: ${ExeSize}MB" -ForegroundColor Green
    } else {
        Write-Host "✗ Executable not found after build." -ForegroundColor Red
        exit 1
    }

    Write-Host ""
}

# Test the build
function Test-Build {
    Write-Host "Testing build..." -ForegroundColor Cyan

    $ExePath = Join-Path $OutputDir "$AppName.exe"

    if (!(Test-Path $ExePath)) {
        Write-Host "✗ Executable not found." -ForegroundColor Red
        return $false
    }

    # Quick test - check if executable runs without errors
    try {
        Write-Host "Running quick test..." -ForegroundColor Yellow
        $Process = Start-Process -FilePath $ExePath -ArgumentList "--version" -PassThru -Wait
        if ($Process.ExitCode -eq 0) {
            Write-Host "✓ Quick test passed." -ForegroundColor Green
            return $true
        } else {
            Write-Host "✗ Quick test failed with exit code $($Process.ExitCode)." -ForegroundColor Red
            return $false
        }
    }
    catch {
        Write-Host "✗ Error running test: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

# Create distribution package
function New-DistributionPackage {
    Write-Host "Creating distribution package..." -ForegroundColor Cyan

    $PackageDir = "$AppName-v$Version-$Platform"
    $PackagePath = Join-Path $OutputDir $PackageDir

    if (Test-Path $PackagePath) {
        Remove-Item -Recurse -Force $PackagePath
    }

    New-Item -ItemType Directory -Path $PackagePath -Force

    # Copy executable
    Copy-Item -Path (Join-Path $OutputDir "$AppName.exe") -Destination $PackagePath

    # Copy additional files
    Copy-Item -Path "README.md" -Destination $PackagePath -ErrorAction SilentlyContinue
    Copy-Item -Path "LICENSE" -Destination $PackagePath -ErrorAction SilentlyContinue

    # Copy assets directory if it exists
    if (Test-Path "assets") {
        Copy-Item -Path "assets" -Destination $PackagePath -Recurse
    }

    # Create batch file for easy execution
    $BatchContent = @"
@echo off
echo Starting Board Game Framework...
echo.

REM Check if executable exists
if not exist "%~dp0$AppName.exe" (
    echo Error: $AppName.exe not found!
    pause
    exit /b 1
)

REM Run the application
start "" "%~dp0$AppName.exe"

if errorlevel 1 (
    echo Error: Application failed to start!
    pause
)
"@

    $BatchContent | Out-File -FilePath (Join-Path $PackagePath "run.bat") -Encoding ASCII

    # Create ZIP archive
    $ZipPath = Join-Path $OutputDir "$PackageDir.zip"
    Compress-Archive -Path $PackagePath -DestinationPath $ZipPath -Force

    $ZipSize = [math]::Round((Get-Item $ZipPath).Length / 1MB, 2)
    Write-Host "✓ Distribution package created: $PackageDir.zip (${ZipSize}MB)" -ForegroundColor Green

    Write-Host ""
}

# Main execution
try {
    Test-Prerequisites
    Initialize-VirtualEnvironment
    Prepare-BuildFiles
    Invoke-PyInstallerBuild

    if (Test-Build) {
        New-DistributionPackage
        Write-Host "=== BUILD SUCCESSFUL ===" -ForegroundColor Green
        Write-Host "Executable: $(Join-Path $OutputDir "$AppName.exe")" -ForegroundColor White
        Write-Host "Package: $(Join-Path $OutputDir "$AppName-v$Version-$Platform.zip")" -ForegroundColor White
    } else {
        Write-Host "=== BUILD COMPLETED WITH WARNINGS ===" -ForegroundColor Yellow
    }
}
catch {
    Write-Host "=== BUILD FAILED ===" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
finally {
    # Cleanup
    if (Test-Path "venv_build") {
        Write-Host "Cleaning up virtual environment..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force "venv_build" -ErrorAction SilentlyContinue
    }

    if (Test-Path "build") {
        Write-Host "Cleaning up build files..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force "build" -ErrorAction SilentlyContinue
    }
}

Write-Host "Build script completed." -ForegroundColor Green