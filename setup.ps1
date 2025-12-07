# setup.ps1 - Automated setup for webcam_detector
# This script creates a virtual environment and installs all dependencies

Write-Host "=== WebCam Detector Setup ===" -ForegroundColor Green
Write-Host ""

# Step 1: Check for Python
Write-Host "Step 1: Checking for Python..."
$pythonCmd = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
    $pythonCmd = "py -3"
    Write-Host "Found: Python launcher (py)" -ForegroundColor Green
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonCmd = "python"
    Write-Host "Found: python command" -ForegroundColor Green
} else {
    Write-Host "ERROR: Python not found on PATH" -ForegroundColor Red
    Write-Host "Please install Python from https://www.python.org/downloads/windows" -ForegroundColor Yellow
    Write-Host "Make sure to check 'Add Python to PATH' during installation"
    exit 1
}

# Step 2: Create virtual environment
Write-Host ""
Write-Host "Step 2: Creating virtual environment (.venv)..."
$venvPath = ".\.venv"
if (Test-Path $venvPath) {
    Write-Host "Virtual environment already exists, skipping creation" -ForegroundColor Yellow
} else {
    Invoke-Expression "$pythonCmd -m venv .venv"
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Virtual environment created successfully" -ForegroundColor Green
    } else {
        Write-Host "ERROR: Failed to create virtual environment" -ForegroundColor Red
        exit 1
    }
}

# Step 3: Activate virtual environment
Write-Host ""
Write-Host "Step 3: Activating virtual environment..."
& .\.venv\Scripts\Activate.ps1
Write-Host "Virtual environment activated" -ForegroundColor Green

# Step 4: Upgrade pip
Write-Host ""
Write-Host "Step 4: Upgrading pip..."
python -m pip install --upgrade pip --quiet
Write-Host "pip upgraded" -ForegroundColor Green

# Step 5: Install dependencies
Write-Host ""
Write-Host "Step 5: Installing dependencies from requirements.txt..."
python -m pip install -r .\requirements.txt --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "ERROR: Failed to install dependencies" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== Setup Complete ===" -ForegroundColor Green
Write-Host ""
Write-Host "To run the webcam detector, execute:" -ForegroundColor Cyan
Write-Host "  python .\webcam_detector.py" -ForegroundColor Yellow
Write-Host ""
Write-Host "Controls:" -ForegroundColor Cyan
Write-Host "  Press 'c' to capture the top detection" -ForegroundColor Yellow
Write-Host "  Press 'q' to quit" -ForegroundColor Yellow
Write-Host ""
Write-Host "Output:" -ForegroundColor Cyan
Write-Host "  - Captured images saved to: ./captures/" -ForegroundColor Yellow
Write-Host "  - Detection log saved to: ./captures/captures.csv" -ForegroundColor Yellow
Write-Host ""
