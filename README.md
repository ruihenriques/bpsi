# BPSI

## Team

- Prof. Rui Henriques: Supervisor
- David Belchior -- 2023-24 MSc Thesis
- Inês Trigueiro -- 2025-26 MSc Thesis
- Mariana Carvalho -- 2025-26 MSc Thesis

## About this project

This project makes an extensive profiling of the prescription, usage and polypharmacy related to psychiatric drugs in Portugal since 2016.

## Basic setup

- Request the prescription and dispensation data from the Portuguese Ministry of Health to Prof. Rui Henriques
- Install the following packages (example for Debian-based Linux distributions):
    ```sudo apt install python3 pip postgresql```
- The following packages may also be required:
    ```sudo apt install python-is-python3 python3-venv```
- Run the `basic_setup.sh` script (`./basic_setup.sh`), which:
    - Creates the virtual environment and adds the project's Python dependencies
    - Creates and populates the database's basic tables
    - Runs the basic migrations

## Run the backend

```
cd bpsiapp
python manage.py runserver
```

## Feature setup

- Prescription metrics (`./prescription_metrics_setup.sh`)
    - Runs the required migrations
- Prescription-based polypharmacy metrics (`./prescription_polypharmacy_setup.sh`)
    - Runs the required migrations
- Time-sensitive polypharmacy metrics (./time_polypharmacy.sh)
    - Runs the first required migration
    - Runs the time-sensitive polypharmacy identification algorithm (`frontend/time_polypharmacy_algorithm.py`)
    - Runs the metrics-related migrations

## Generate visualisation graphs and statistics

- **Important**: The backend must be running!
- Prescription metrics
    ```
    cd graphs
    python prescriptions.py
    ```
    - Available metrics
        - By year, age group, gender and drug name/class **only**
            - Number of patients
        - By year, drug name, drug class, district, municipality + district, NUTS III, NUTS II, NUTS I, age group and gender
            - Prescribed/Dispensed boxes
            - Prescribed/Dispensed DDDs
            - MSRP/Government copayment
            - Prescription count