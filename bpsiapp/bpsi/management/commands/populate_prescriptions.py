from bpsi.models import Location
from django.db import connection
from .utils import check_district_name, check_municipality_name, check_med_specialty_name, insert_locations
import locale
import csv
import os.path

locale.setlocale(locale.LC_ALL, "")
path = "/home/funky/tese/data/Prescricao_Dispensa/"
psych_drugs = ["Escitalopram", "Brotizolam", "Diazepam", "Paroxetina", "Sertralina", "Haloperidol", "Trazodona", "Amitriptilina", "Fluoxetina", "Lorazepam", "Bromazepam", "Midazolam", "Clorazepato dipotássico", "Alprazolam", "Flurazepam", "Levomepromazina", "Clobazam", "Quetiapina", "Olanzapina", "Mirtazapina", "Sulpirida", "Fluvoxamina", "Cloxazolam", "Oxazepam", "Tiaprida", "Venlafaxina", "Mexazolam", "Clomipramina", "Amissulprida", "Temazepam", "Maprotilina", "Dosulepina", "Estazolam", "Risperidona", "Ciamemazina", "Citalopram", "Duloxetina", "Aripiprazol", "Loprazolam", "Cetazolam", "Imipramina", "Vortioxetina", "Clorodiazepóxido", "Melperona", "Clorpromazina", "Moclobemida", "Nortriptilina", "Zuclopentixol", "Paliperidona", "Trimipramina", "Zotepina", "Flupentixol", "Milnaciprano", "Ziprasidona", "Reboxetina", "Pimozida", "Pirlindol", "Prazepam", "Mianserina", "Triazolam", "Flufenazina"]
psych_drugs = {drug: True for drug in psych_drugs} # Faster lookup

age_groups = {
    "[-18]": "0-17",
    "[18-29]": "18-29",
    "[30-39]": "30-39",
    "[40-49]": "40-49",
    "[50-59]": "50-59",
    "[60-69]": "60-69",
    "[70-79]": "70-79",
    "[+80]": "80+"
}

def populate_prescriptions(min_year, max_year, locations_dict, municipalities):
    locations, prescription_dict = [], {}
    presc_writer_file = f"{path}temp_presc.csv"
    presc_drugs_writer_file = f"{path}temp_presc_drugs.csv"
    csv_written = os.path.isfile(presc_writer_file) and os.path.isfile(presc_drugs_writer_file)
    print("Processing prescriptions...")
    if locations_dict == {}:
        print("\tFetching locations...")
        locations_dict = {id: True for id in Location.objects.all().values_list("id", flat=True)}
    if csv_written: # This is useless if we are going to read from the CSVs afterwards
        for year in range(min_year, max_year + 1):
            for week in range(1, 54):
                print(f"\tProcessing locations from {year}, week {week}...")
                reader = csv.reader(open(f"{path}{year}/{'w' if year < 2020 else 'W'}{str(week).zfill(2)}-{year}.txt", "r", encoding="utf-8"), delimiter="|")
                next(reader) # Skip header
                for row in reader:
                    if year < 2020:
                        location_id, district, municipality, drug = row[3], row[4], row[5], row[9]
                    else:
                        location_id, district, municipality, drug = row[13], row[14], row[2], row[7]
                    if drug not in psych_drugs:
                        continue # Prescription already checked / Irrelevant drug
                    if location_id not in locations_dict:
                        # Location not checked yet
                        locations_dict[location_id] = True
                        municipality = check_municipality_name(municipality)
                        if year < 2020:
                            district = check_district_name(district)
                        else:
                            district = municipalities[municipality].district if municipality != "-1" else "-1"
                            if municipality == "Lagoa (Algarve)":
                                municipality = "Lagoa"
                        locations.append(Location(id=location_id, municipality=municipality, district=district))
    else:
        presc_writer_fp = open(presc_writer_file, "w", encoding="utf-8")
        presc_writer = csv.writer(presc_writer_fp, delimiter="|")
        presc_drugs_writer_fp = open(presc_drugs_writer_file, "w", encoding="utf-8")
        presc_drugs_writer = csv.writer(presc_drugs_writer_fp, delimiter="|")
        for year in range(min_year, max_year + 1):
            for week in range(1, 54):
                print(f"\tProcessing prescriptions from {year}, week {week}...")
                prescriptions, presc_drugs = [], []
                reader = csv.reader(open(f"{path}{year}/{'w' if year < 2020 else 'W'}{str(week).zfill(2)}-{year}.txt", "r", encoding="utf-8"), delimiter="|")
                next(reader) # Skip header
                for row in reader:
                    if year < 2020:
                        if len(row) == 17:
                            (_, user_id, presc_id, location_id, district, municipality, age_group, gender, med_specialty, drug, \
                             drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty, regular_price, copayment) = row
                            regular_price, copayment = regular_price.replace(",", "."), copayment.replace(",", ".")
                        else:
                            # Some drugs may not have a price or copayment
                            (_, user_id, presc_id, location_id, district, municipality, age_group, gender, med_specialty, drug, \
                             drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty) = row
                            regular_price, copayment = None, None
                    else:
                        if len(row) == 19:
                            (_, presc_id, _, med_specialty, user_id, gender, age_group, drug, drug_mode, drug_box, drug_dosage, \
                             prescribed_qty, _, location_id, municipality, _, dispensed_qty, regular_price, copayment) = row
                            regular_price, copayment = regular_price.replace(",", "."), copayment.replace(",", ".")
                        else:
                            # Some drugs may not have a price or copayment
                            (_, presc_id, _, med_specialty, user_id, gender, age_group, drug, drug_mode, drug_box, drug_dosage, \
                             prescribed_qty, _, location_id, municipality, _, dispensed_qty) = row
                            regular_price, copayment = None, None
                    age_group = age_groups[age_group]
                    if drug not in psych_drugs:
                        continue # Prescription already checked / Irrelevant drug
                    if drug == "Cloropromazina":
                        drug = "Clorpromazina"
                    med_specialty = check_med_specialty_name(med_specialty)
                    prescribed_qty, dispensed_qty = int(prescribed_qty), int(dispensed_qty)
                    drug_mode = drug_mode.replace(", ", " - ")
                    drug_box = drug_box.replace(" - ", " ") \
                                       .replace("1 unidade(s)", "1x") \
                                       .replace("Recipiente unidose", "Unidose") \
                                       .replace(" (6 comp. pêssego + 3 comp. amarelos + 1 comp. branco)", "")
                    drug_dosage = drug_dosage.replace("(25 mg) + (100 mg) + (200 mg)", "25mg+100mg+200mg")
                    if location_id not in locations_dict:
                        # Location not checked yet
                        locations_dict[location_id] = True
                        municipality = check_municipality_name(municipality)
                        if year < 2020:
                            district = check_district_name(district)
                        else:
                            district = municipalities[municipality].district if municipality != "-1" else "-1"
                            if municipality == "Lagoa (Algarve)":
                                municipality = "Lagoa"
                        locations.append(Location(id=location_id, municipality=municipality, district=district))
                    if presc_id not in prescription_dict:
                        # Prescription not checked yet
                        prescription_dict[presc_id] = True
                        prescriptions.append((presc_id, user_id, week, year, age_group, gender, location_id, med_specialty))
                    presc_drugs.append((drug, drug_mode, drug_box, drug_dosage, presc_id, prescribed_qty, dispensed_qty, regular_price, copayment))
                print("\t\tWriting data to CSV...")
                write_prescriptions(prescriptions, presc_drugs, presc_writer, presc_drugs_writer)
        presc_writer_fp.close()
        presc_drugs_writer_fp.close()
    insert_locations(locations)
    insert_prescriptions(presc_writer_file, presc_drugs_writer_file)
    return locations_dict

def write_prescriptions(prescriptions, presc_drugs, presc_writer, presc_drugs_writer):
    presc_writer.writerows(prescriptions)
    presc_drugs_writer.writerows(presc_drugs)

def insert_prescriptions(presc_writer_file, presc_drugs_writer_file):
    with connection.cursor() as cursor:
        print("\tInserting prescriptions...")
        cursor.copy_from(open(presc_writer_file, "r", encoding="utf-8"), "bpsi_prescription", sep="|", null="", columns=("prescription_id", "user", "week", "year", "age_group", "gender", "prescription_location_id", "med_specialty"))
        print("\tInserting prescription drugs...")
        cursor.copy_from(open(presc_drugs_writer_file, "r", encoding="utf-8"), "bpsi_prescriptiondrug", sep="|", null="", columns=("drug", "mode", "box", "dosage_per_unit", "prescription_id", "prescribed_qty", "dispensed_qty", "regular_price", "copayment"))