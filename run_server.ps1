param(
	[string]$PythonExe = $env:PYTHON_EXE,
	[string]$BindHost = $null,
	[int]$Port = $env:PORT -as [int]
)

if (-not $BindHost -or $BindHost.Trim() -eq '') { $BindHost = $env:HOST }
if (-not $BindHost -or $BindHost.Trim() -eq '') { $BindHost = '127.0.0.1' }

if (-not $Port) { $Port = 8000 }

if (-not $PythonExe -or -not (Test-Path $PythonExe)) {
	# fallback to python in PATH
	$cmd = Get-Command python -ErrorAction SilentlyContinue
	if ($cmd) { $PythonExe = $cmd.Source }
}
if (-not $PythonExe) {
	Write-Error "Python executable not found. Provide -PythonExe or set PYTHON_EXE env var."
	exit 1
}
Write-Host "Using Python: $PythonExe"
Write-Host "Starting CollabDocs server..."
if (-Not (Test-Path "requirements.txt")) { Write-Error "Run from project root where requirements.txt resides."; exit 1 }
Write-Host "Installing dependencies (idempotent)..."
& $PythonExe -m pip install -r requirements.txt | Out-Null
function Start-Server {
    param([int]$P)
    Write-Host ("Attempting to launch server on http://{0}:{1}" -f $BindHost, $P) -ForegroundColor Green
    & $PythonExe -m uvicorn "collabdocs.app.main:app" --host $BindHost --port $P
}

$maxAttempts = 5
for ($i=0; $i -lt $maxAttempts; $i++) {
	try {
		Start-Server -P $Port
		break
	} catch {
		Write-Warning "Port $Port in use. Trying next port.";
		$Port++
		if ($i -eq ($maxAttempts-1)) { Write-Error "Unable to bind to a free port after $maxAttempts attempts."; exit 1 }
	}
}
