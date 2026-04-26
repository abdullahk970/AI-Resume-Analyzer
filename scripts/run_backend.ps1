param(
    [string]$ServerHost = "0.0.0.0",
    [int]$Port = 8000
)

$root = Split-Path -Parent $PSScriptRoot
Set-Location "$root\backend"
python -m uvicorn app.main:app --reload --host $ServerHost --port $Port