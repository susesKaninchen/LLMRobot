param(
    [string]$PythonVersion = "3.12"
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Resolve-Path (Join-Path $ScriptDir "..")
Set-Location $RootDir

Write-Host "[1/4] Entferne .venv (falls vorhanden)"
if (Test-Path ".venv") {
    Remove-Item -Recurse -Force ".venv"
}

Write-Host "[2/4] Stelle Python $PythonVersion ueber uv bereit"
uv python install $PythonVersion

Write-Host "[3/4] Synchronisiere Abhaengigkeiten"
uv sync --python $PythonVersion

Write-Host "[4/4] Fertig. Test-Start: uv run llmrobot --mission \"Setze die LED auf Rot\""
