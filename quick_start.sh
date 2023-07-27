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
python manage.py makemigrations
rm -f bpsi/migrations/prescription_drug_migration.py
cp bpsi/migrations/prescription_drug_migration.py.example bpsi/migrations/prescription_drug_migration.py
python manage.py migrate

# Populate database
chmod +x populate.sh
./populate.sh