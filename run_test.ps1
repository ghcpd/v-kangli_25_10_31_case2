# CollabDocs Test Runner for Windows
# Automatically runs all tests and generates reports

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "CollabDocs Test Suite" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment is activated
if (-not $env:VIRTUAL_ENV) {
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    & ".\venv\Scripts\Activate.ps1"
}

# Create test reports directory
if (!(Test-Path "test_reports")) {
    New-Item -ItemType Directory -Path "test_reports" | Out-Null
}

# Get timestamp for report
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$reportFile = "test_reports\test_report_$timestamp.txt"
$htmlReport = "test_reports\test_report_$timestamp.html"
$coverageReport = "test_reports\coverage_$timestamp.txt"

Write-Host "Running tests..." -ForegroundColor Yellow
Write-Host "Report will be saved to: $reportFile" -ForegroundColor Gray
Write-Host ""

# Run pytest with verbose output and generate reports
$testOutput = & python -m pytest tests/ -v --tb=short --color=yes --durations=10 2>&1
$testExitCode = $LASTEXITCODE

# Save output to file
$testOutput | Out-File -FilePath $reportFile -Encoding UTF8

# Display output
$testOutput | Write-Host

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
if ($testExitCode -eq 0) {
    Write-Host "✓ All tests passed!" -ForegroundColor Green
} else {
    Write-Host "✗ Some tests failed." -ForegroundColor Red
}
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Test report saved to: $reportFile" -ForegroundColor Green
Write-Host ""

# Generate HTML report if pytest-html is installed
try {
    pip show pytest-html | Out-Null
    Write-Host "Generating HTML report..." -ForegroundColor Yellow
    & python -m pytest tests/ --html="$htmlReport" --self-contained-html -q
    Write-Host "HTML report saved to: $htmlReport" -ForegroundColor Green
} catch {
    Write-Host "pytest-html not installed. Skipping HTML report." -ForegroundColor Yellow
}

# Run coverage if pytest-cov is installed
try {
    pip show pytest-cov | Out-Null
    Write-Host ""
    Write-Host "Running coverage analysis..." -ForegroundColor Yellow
    $coverageOutput = & python -m pytest tests/ --cov=app --cov-report=term --cov-report=html:test_reports\coverage_html_$timestamp 2>&1
    $coverageOutput | Out-File -FilePath $coverageReport -Encoding UTF8
    $coverageOutput | Write-Host
    Write-Host "Coverage report saved to: test_reports\coverage_html_$timestamp" -ForegroundColor Green
} catch {
    Write-Host "pytest-cov not installed. Skipping coverage analysis." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Test execution completed!" -ForegroundColor Green
Write-Host ""

exit $testExitCode
