# run_project.ps1

Write-Host "==============================="
Write-Host " MRF Traffic Optimizer Startup "
Write-Host "==============================="

# Activate virtual environment
if (Test-Path ".\.venv\Scripts\Activate.ps1") {
    Write-Host "[*] Activating Python Virtual Environment..." -ForegroundColor Green
    & ".\.venv\Scripts\Activate.ps1"
} else {
    Write-Host "[!] Virtual environment not found at .\.venv" -ForegroundColor Red
}

# Start the Map Server
Write-Host "[*] Launching Eclipse SUMO Server..." -ForegroundColor Green
Start-Process sumo-gui -ArgumentList "-c simulation.sumocfg --remote-port 8813" -WorkingDirectory "map_environment"

# Brief pause to let the GUI initialize port 8813
Start-Sleep -Seconds 2

# Start the Python AI Brain
Write-Host "[*] Initiating Python AI Brain..." -ForegroundColor Green
Start-Process "python" -ArgumentList "-u ai_brain/main.py" -WorkingDirectory "."

Write-Host "[SUCCESS] Simulation components deployed. Check your new windows." -ForegroundColor Cyan
