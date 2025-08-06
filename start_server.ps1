#!/usr/bin/env pwsh
# PowerShell script to start the Building Defect Detector server

Write-Host "🏗️ Starting DDS Academy Building Defect Detector..." -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Change to the script directory
Set-Location $PSScriptRoot

# Check Python installation
Write-Host "🔍 Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ and try again" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if virtual environment exists
if (Test-Path ".venv") {
    Write-Host "🐍 Activating virtual environment..." -ForegroundColor Yellow
    & ".venv\Scripts\Activate.ps1"
}

# Install dependencies if needed
Write-Host "📦 Checking dependencies..." -ForegroundColor Yellow
try {
    python -c "import flask" 2>$null
    Write-Host "✅ Dependencies are installed" -ForegroundColor Green
} catch {
    Write-Host "📥 Installing required packages..." -ForegroundColor Yellow
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
}

# Create necessary directories
Write-Host "📂 Setting up environment..." -ForegroundColor Yellow
if (!(Test-Path "uploads")) {
    New-Item -ItemType Directory -Name "uploads" | Out-Null
    Write-Host "✅ Created uploads directory" -ForegroundColor Green
}

Write-Host ""
Write-Host "🚀 Starting Flask application..." -ForegroundColor Green
Write-Host "🌐 Open your browser and go to: http://localhost:7777" -ForegroundColor Cyan
Write-Host "📋 Click 'Reports' to test the date formatting fix!" -ForegroundColor Cyan
Write-Host "⚠️ Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start the Flask app
python app.py
