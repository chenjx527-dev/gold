$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$pythonCandidates = @(
    @{ Label = "3.13"; Command = "py"; Args = @("-3.13") },
    @{ Label = "3.11"; Command = "py"; Args = @("-3.11") },
    @{ Label = "3.14"; Command = "py"; Args = @("-3.14") },
    @{ Label = "python"; Command = "python"; Args = @() }
)

$selected = $null
foreach ($candidate in $pythonCandidates) {
    try {
        & $candidate.Command @($candidate.Args + "--version") | Out-Null
        if ($LASTEXITCODE -eq 0) {
            $selected = $candidate
            break
        }
    }
    catch {
    }
}

if (-not $selected) {
    throw "No compatible Python interpreter was found."
}

Write-Host "Using Python $($selected.Label): $($selected.Command) $($selected.Args -join ' ')"

if (-not (Test-Path ".venv")) {
    & $selected.Command @($selected.Args + @("-m", "venv", ".venv"))
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to create virtual environment."
    }
}

$venvPython = Join-Path $root ".venv\Scripts\python.exe"
& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -r requirements.txt

$hasNvidia = $false
try {
    & nvidia-smi | Out-Null
    if ($LASTEXITCODE -eq 0) {
        $hasNvidia = $true
    }
}
catch {
}

if ($hasNvidia) {
    Write-Host "NVIDIA GPU detected. Installing CUDA-enabled PyTorch."
    & $venvPython -m pip install --upgrade --force-reinstall torch --index-url https://download.pytorch.org/whl/cu121
}
else {
    Write-Host "No NVIDIA GPU detected. Installing CPU PyTorch."
    & $venvPython -m pip install --upgrade torch
}

Write-Host "Virtual environment is ready at .venv"
