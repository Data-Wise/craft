#!/bin/bash
# Unified Hub v2.0 Test Runner
# Runs all Hub tests (existing + enhanced)

set -e  # Exit on error

echo "======================================================================="
echo "🧪 Hub v2.0 Comprehensive Test Suite"
echo "======================================================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Track results
TOTAL_PASSED=0
TOTAL_FAILED=0
START_TIME=$(date +%s)

# Function to run a test suite
run_test_suite() {
    local test_file=$1
    local test_name=$2

    echo "Running: $test_name"
    echo "-----------------------------------"

    if python3 "$test_file"; then
        echo -e "${GREEN}✅ $test_name PASSED${NC}"
        TOTAL_PASSED=$((TOTAL_PASSED + 1))
    else
        echo -e "${RED}❌ $test_name FAILED${NC}"
        TOTAL_FAILED=$((TOTAL_FAILED + 1))
    fi
    echo ""
}

# Change to project root
cd "$(dirname "$0")/.."

echo "═══════════════════════════════════════════════════════════════════════"
echo "Phase 1: Existing Tests"
echo "═══════════════════════════════════════════════════════════════════════"
echo ""

run_test_suite "tests/test_hub_discovery.py" "Discovery Engine"
run_test_suite "tests/test_hub_layer2.py" "Layer 2 Navigation"
run_test_suite "tests/test_hub_layer3.py" "Layer 3 Detail"
run_test_suite "tests/test_hub_integration.py" "Integration"

echo "═══════════════════════════════════════════════════════════════════════"
echo "Phase 2: Enhanced Tests"
echo "═══════════════════════════════════════════════════════════════════════"
echo ""

run_test_suite "tests/test_hub_yaml_edge_cases.py" "YAML Parser Edge Cases"
run_test_suite "tests/test_hub_e2e_focused.py" "E2E Workflows"

# Calculate duration
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))

# Summary
echo "======================================================================="
echo "📊 Test Summary"
echo "======================================================================="
echo ""
echo "Test Suites: $((TOTAL_PASSED + TOTAL_FAILED)) total"
echo -e "  ${GREEN}Passed: $TOTAL_PASSED${NC}"
if [ $TOTAL_FAILED -gt 0 ]; then
    echo -e "  ${RED}Failed: $TOTAL_FAILED${NC}"
fi
echo ""
echo "Duration: ${DURATION}s"
echo ""

if [ $TOTAL_FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All test suites passed!${NC}"
    exit 0
else
    echo -e "${RED}❌ Some test suites failed${NC}"
    exit 1
fi
