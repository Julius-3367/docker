#!/bin/bash
set -e

mkdir -p /logs/agent

# Run the oracle Python script which reads the CSVs and writes /logs/agent/output.json
python3 /solution/_compute_oracle.py

echo "Oracle solution complete. Output at /logs/agent/output.json"
