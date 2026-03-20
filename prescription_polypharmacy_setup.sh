#!/bin/bash
set -euo pipefail

# Activate virtual environment
source bpsienv/bin/activate

# Create views
cd bpsiapp/bpsi/migrations/polypharmacy
for file in *.txt; do
    cp -- "$file" "../${file%.txt}.py"
done

cd ../../..
python manage.py migrate