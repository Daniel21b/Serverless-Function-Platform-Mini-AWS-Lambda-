#!/bin/bash

# Mini Lambda Test Examples
# This script demonstrates various usage scenarios for the Mini Lambda platform

echo "🚀 Testing Mini Lambda Serverless Function Platform"
echo "=================================================="

BASE_URL="http://127.0.0.1:5000"

echo ""
echo "1. Health Check"
echo "---------------"
curl -s -X GET $BASE_URL/health | python -m json.tool

echo ""
echo "2. Simple Print Statement"
echo "-------------------------"
curl -s -X POST -H "Content-Type: application/json" \
-d '{"code": "print(\"Hello, Mini Lambda!\")"}' \
$BASE_URL/execute | python -m json.tool

echo ""
echo "3. Mathematical Calculation"
echo "---------------------------"
curl -s -X POST -H "Content-Type: application/json" \
-d '{"code": "result = sum(range(1, 101)); print(f\"Sum of 1-100: {result}\")"}' \
$BASE_URL/execute | python -m json.tool

echo ""
echo "4. Loop with Multiple Outputs"
echo "-----------------------------"
curl -s -X POST -H "Content-Type: application/json" \
-d '{"code": "for i in range(3):\n  print(f\"Iteration {i+1}\")"}' \
$BASE_URL/execute | python -m json.tool

echo ""
echo "5. Python Version Information"
echo "-----------------------------"
curl -s -X POST -H "Content-Type: application/json" \
-d '{"code": "import sys; print(f\"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}\")"}' \
$BASE_URL/execute | python -m json.tool

echo ""
echo "6. Error Handling - Syntax Error"
echo "--------------------------------"
curl -s -X POST -H "Content-Type: application/json" \
-d '{"code": "print(\"Hello\"\nprint(\"World\")"}' \
$BASE_URL/execute | python -m json.tool

echo ""
echo "7. Timeout Test (6 second sleep with 5 second timeout)"
echo "------------------------------------------------------"
curl -s -X POST -H "Content-Type: application/json" \
-d '{"code": "import time; time.sleep(6)"}' \
$BASE_URL/execute | python -m json.tool

echo ""
echo "8. Request Validation - Missing Code Field"
echo "------------------------------------------"
curl -s -X POST -H "Content-Type: application/json" \
-d '{"invalid": "data"}' \
$BASE_URL/execute | python -m json.tool

echo ""
echo "9. Request Validation - Empty Code"
echo "----------------------------------"
curl -s -X POST -H "Content-Type: application/json" \
-d '{"code": ""}' \
$BASE_URL/execute | python -m json.tool

echo ""
echo "✅ All tests completed!"
echo ""
echo "📊 Check the logs directory for execution history:"
echo "   ls -la logs/"
echo ""
echo "📋 View today's execution log:"
echo "   cat logs/executions_$(date +%Y-%m-%d).jsonl"
