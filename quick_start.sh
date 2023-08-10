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
python manage.py migrate

# Populate database
python manage.py populate

# Add some foreign key constraints
rm -f bpsi/migrations/additional_migrations.py
cp bpsi/migrations/additional_migrations.py.example bpsi/migrations/additional_migrations.py
python manage.py makemigrations
python manage.py migrate