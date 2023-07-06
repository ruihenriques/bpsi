python -m venv env
source env/bin/activate
pip install -r requirements.txt
pip install -e .
cd bpsi/database
chmod +x populate.sh
./populate.sh