#!/bin/bash
set -euo pipefail

# Activate virtual environment
source bpsienv/bin/activate

# Create views required to run the algorithm
cd bpsiapp/bpsi/migrations/time_polypharmacy_stage1
for file in *.txt; do
    cp -- "$file" "../${file%.txt}.py"
done

cd ../../..
python manage.py migrate

cd ../frontend
python time_polypharmacy_algorithm.py

# Create remaining views
cd ../bpsiapp/bpsi/migrations/time_polypharmacy_stage2
for file in *.txt; do
    cp -- "$file" "../${file%.txt}.py"
done

cd ../../..
python manage.py migrate