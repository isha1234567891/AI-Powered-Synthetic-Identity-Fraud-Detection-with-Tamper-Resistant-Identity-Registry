#!/bin/bash
# Test runner script

echo "=========================================="
echo "Running Unit Tests"
echo "=========================================="
echo ""

# Run all tests
pytest backend/tests/ -v

echo ""
echo "=========================================="
echo "Test Coverage Report"
echo "=========================================="
echo ""

# Run with coverage
pytest backend/tests/ --cov=backend --cov-report=term-missing

echo ""
echo "=========================================="
echo "Tests Complete!"
echo "=========================================="
