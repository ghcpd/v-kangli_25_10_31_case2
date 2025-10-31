param(
  [switch]$Coverage,
  [string]$PythonExe = $env:PYTHON_EXE
)
if (-not $PythonExe -or -not (Test-Path $PythonExe)) {
  $cmd = Get-Command python -ErrorAction SilentlyContinue
  if ($cmd) { $PythonExe = $cmd.Source }
}
if (-not $PythonExe) { Write-Error "Python executable not found. Provide -PythonExe or set PYTHON_EXE."; exit 1 }
Write-Host "Using Python: $PythonExe"
Write-Host "Running tests..."
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
& $PythonExe -m pip install -r requirements.txt | Out-Null
if (!(Test-Path reports)) { New-Item -ItemType Directory -Path reports | Out-Null }
if ($Coverage) {
  & $PythonExe -m pytest --junitxml=reports/junit.xml --maxfail=1 -q
} else {
  & $PythonExe -m pytest --junitxml=reports/junit.xml -q
}
& $PythonExe scripts/generate_report.py
Write-Host "Report written to reports/test_report.txt" -ForegroundColor Green
Get-Content reports/test_report.txt
