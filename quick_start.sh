#!/bin/bash

# Create virtual environment
python -m venv bpsienv
source bpsienv/bin/activate

# Create database
psql -U $(awk -F'"' '/DB_USER/ {print $2}' .env) -d postgres -c "CREATE DATABASE bpsi;"

# Install dependencies
pip install -r requirements.txt
cd bpsiapp/
pip install -e .

# Create migrations
ls | grep -P "^[0-9A-z]*_migration[s]?.py$" | xargs -d"\n" rm
python manage.py makemigrations
python manage.py migrate

# Populate database
python manage.py populate

# Add some foreign key constraints
cd bpsi/migrations
for file in *.txt; do
    cp -- "$file" "${file%.txt}.py"
done

cd ../..
python manage.py migrate