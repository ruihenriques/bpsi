import pandas as pd
import requests

url = "http://localhost:8000/bpsi/prescriptions"

def get_prescription_dataframe(columns, metrics):
    data = requests.get(url, json={"columns": columns, "metrics": metrics})
    return pd.DataFrame.from_records(data.json())

if __name__ == "__main__":
    print(get_prescription_dataframe(["year", "drug_type"], ["prescription_count"]))