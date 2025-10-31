#!/bin/bash

# CollabDocs Test Runner
# Automatically runs all tests and generates reports

set -e

echo "======================================"
echo "CollabDocs Test Suite"
echo "======================================"
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Create test reports directory
mkdir -p test_reports

# Get timestamp for report
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
REPORT_FILE="test_reports/test_report_${TIMESTAMP}.txt"
HTML_REPORT="test_reports/test_report_${TIMESTAMP}.html"
COVERAGE_REPORT="test_reports/coverage_${TIMESTAMP}.txt"

echo "Running tests..."
echo "Report will be saved to: $REPORT_FILE"
echo ""

# Run pytest with verbose output and generate reports
pytest tests/ \
    -v \
    --tb=short \
    --color=yes \
    --durations=10 \
    | tee "$REPORT_FILE"

# Capture exit code
TEST_EXIT_CODE=$?

echo ""
echo "======================================"
if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo "✓ All tests passed!" 
    echo "======================================"
else
    echo "✗ Some tests failed."
    echo "======================================"
fi
echo ""
echo "Test report saved to: $REPORT_FILE"
echo ""

# Generate HTML report if pytest-html is installed
if pip show pytest-html &> /dev/null; then
    echo "Generating HTML report..."
    pytest tests/ \
        --html="$HTML_REPORT" \
        --self-contained-html \
        -q
    echo "HTML report saved to: $HTML_REPORT"
fi

# Run coverage if pytest-cov is installed
if pip show pytest-cov &> /dev/null; then
    echo ""
    echo "Running coverage analysis..."
    pytest tests/ \
        --cov=app \
        --cov-report=term \
        --cov-report=html:test_reports/coverage_html_${TIMESTAMP} \
        | tee "$COVERAGE_REPORT"
    echo "Coverage report saved to: test_reports/coverage_html_${TIMESTAMP}"
fi

echo ""
echo "Test execution completed!"
echo ""

exit $TEST_EXIT_CODE
