python -m venv bpsienv
source bpsienv/bin/activate
pip install -r requirements.txt
cd bpsiapp/
pip install -e .
python manage.py makemigrations
python manage.py migrate
chmod +x populate.sh
./populate.sh