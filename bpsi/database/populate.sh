if ! python db_connection.py; then
    echo "ERROR: Database connection failed"
    exit 1
fi

if ! python db_others.py; then
    echo "ERROR: Could not load utility data"
    exit 1
fi

python db_dosage.py && python db_prescription.py && python db_poliprescription.py && python db_records.py