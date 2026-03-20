#!/bin/bash
set -euo pipefail

# Create and activate virtual environment
python -m venv bpsienv
source bpsienv/bin/activate

# Create database
psql -U $(awk -F'"' '/DB_USER/ {print $2}' .env) -d postgres -c "CREATE DATABASE bpsi;"

# Install dependencies
pip install -r requirements.txt
cd bpsiapp/
pip install -e .

# Create migrations
cd bpsi/migrations
rm -f *.py
rm -rf __pycache__
touch __init__.py
cd ../..
python manage.py makemigrations
python manage.py migrate

# Populate database
python manage.py populate

# Create basic views
cd bpsi/migrations/basic
for file in *.txt; do
    cp -- "$file" "../${file%.txt}.py"
done

cd ../../..
python manage.py migrate