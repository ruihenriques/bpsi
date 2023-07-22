python -m venv bpsienv
source bpsienv/bin/activate
pip install -r requirements.txt
cd bpsiapp/
pip install -e .
cd bpsi/populate
chmod +x populate.sh
./populate.sh