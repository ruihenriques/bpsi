import csv
from bpsi.models import Location
from django.db import connection
from django.core.management.base import BaseCommand
import locale

locale.setlocale(locale.LC_ALL, "")
path = "/home/funky/tese/data/Prescricao_Dispensa/"
min_year = 2016
max_year = 2019
psych_drugs = ["Escitalopram", "Brotizolam", "Diazepam", "Paroxetina", "Sertralina", "Haloperidol", "Trazodona", "Amitriptilina", "Fluoxetina", "Lorazepam", "Bromazepam", "Midazolam", "Clorazepato dipotássico", "Alprazolam", "Flurazepam", "Levomepromazina", "Clobazam", "Quetiapina", "Olanzapina", "Mirtazapina", "Sulpirida", "Fluvoxamina", "Cloxazolam", "Oxazepam", "Tiaprida", "Venlafaxina", "Mexazolam", "Clomipramina", "Amissulprida", "Temazepam", "Maprotilina", "Dosulepina", "Estazolam", "Risperidona", "Ciamemazina", "Citalopram", "Duloxetina", "Aripiprazol", "Loprazolam", "Cetazolam", "Imipramina", "Vortioxetina", "Clorodiazepóxido", "Melperona", "Clorpromazina", "Moclobemida", "Nortriptilina", "Zuclopentixol", "Paliperidona", "Trimipramina", "Zotepina", "Flupentixol", "Milnaciprano", "Ziprasidona", "Reboxetina", "Pimozida", "Pirlindol", "Prazepam", "Mianserina", "Triazolam", "Flufenazina"]
psych_drugs = {drug: True for drug in psych_drugs}
correct_med_specialties = {
    "Cirurgia Plástica Reconstrutiva E Estética": "Plástica E Reconstrutiva",
    "Cirurgia Plástica E Reconstrutiva E Estética": "Plástica E Reconstrutiva",
    "Psiquiatria Da Infância E Adolescência": "Psiquiatria Infancia Adolesc",
    "Cirurgia Cardio-Torácica": "Cirurgia Cardiotorácica",
    "Nao Especialistas": "-1"
}

correct_municipality_names = {
    "Castanheira de Pêra": "Castanheira de Pera",
    "Vila da Praia da Vitória": "Praia da Vitória",
}

class Command(BaseCommand):

    def check_med_specialty_name(self, name):
        name = name.title()
        if "Infecciologia" in name:
            return "Infecciologia"
        try:
            return correct_med_specialties[name]
        except KeyError:
            return name
        
    def check_municipality_name(self, name):
        if name == "-1": # Unknown municipality
            return None
        try:
            return correct_municipality_names[name]
        except KeyError:
            return name
        
    def check_district_name(self, name):
        """Municipality database only includes
        the district name, excluding the "Ilha" prefix"""
        return name.replace("Ilha das ", "") \
                   .replace("Ilha da ", "") \
                   .replace("Ilha de ", "") \
                   .replace("Ilha do ", "") \
                   .replace("Ilha ", "")

    def process_locations(self, folder):
        locations_dict, locations = {}, []
        for year in range(min_year, max_year + 1):
            for week in range(1, 54):
                print(f"Processing locations from {year}, week {week}")
                reader = csv.reader(open(f"{folder}{year}/w{str(week).zfill(2)}-{year}.txt", "r", encoding="utf-8"), delimiter="|")
                next(reader)
                for row in reader:
                    id = row[3]
                    if id in locations_dict:
                        continue
                    locations_dict[id] = True
                    district = self.check_district_name(row[4])
                    municipality = self.check_municipality_name(row[5])
                    locations.append(Location(id=id, municipality=municipality, district=district))
        self.insert_locations(locations)

    def process_prescriptions(self, folder):
        prescription_dict, count = {}, 0
        prescription_query = "INSERT INTO bpsi_prescription VALUES "
        presc_drug_query = "INSERT INTO bpsi_prescriptiondrug (drug, mode, box, dosage_per_unit, prescription_id) VALUES "
        for year in range(min_year, max_year + 1):
            for week in range(1, 54):
                print(f"Processing prescriptions from {year}, week {week}")
                reader = csv.reader(open(f"{folder}{year}/w{str(week).zfill(2)}-{year}.txt", "r", encoding="utf-8"), delimiter="|")
                next(reader)
                for row in reader:
                    if len(row) == 17:
                        (_, user_id, presc_id, location_id, _, _, age_group, gender, med_specialty, drug, \
                        drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty, regular_price, copayment) = row
                        regular_price, copayment = f"'{locale.atof(regular_price)}'", f"'{locale.atof(copayment)}'"
                    else:
                        # Some drugs may not have a price or copayment
                        (_, user_id, presc_id, location_id, _, _, age_group, gender, med_specialty, drug, \
                        drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty) = row
                        regular_price, copayment = "NULL", "NULL"
                    if drug not in psych_drugs:
                        continue # Prescription already checked / Irrelevant drug
                    if drug == "Cloropromazina":
                        drug = "Clorpromazina"
                    med_specialty = self.check_med_specialty_name(med_specialty)
                    prescribed_qty, dispensed_qty = int(prescribed_qty), int(dispensed_qty)
                    drug_mode = drug_mode.replace(", ", " - ")
                    drug_box = drug_box.replace(" - ", " ") \
                                    .replace("1 unidade(s)", "1x") \
                                    .replace("Recipiente unidose", "Unidose") \
                                    .replace(" (6 comp. pêssego + 3 comp. amarelos + 1 comp. branco)", "")
                    drug_dosage = drug_dosage.replace("(25 mg) + (100 mg) + (200 mg)", "25mg+100mg+200mg")
                    if presc_id not in prescription_dict:
                        # Prescription not checked yet
                        prescription_dict[presc_id] = True
                        prescription_query += f"('{presc_id}', '{user_id}', '{week}', '{year}', '{age_group}', '{gender}', '{med_specialty}', '{location_id}', '{prescribed_qty}', '{dispensed_qty}', {regular_price}, {copayment}), "
                    presc_drug_query += f"('{drug}', '{drug_mode}', '{drug_box}', '{drug_dosage}', '{presc_id}'), "
                    count += 1
                    if count == 100000: # Sweet spot to insert data quickly
                        print("Inserting data...")
                        self.insert_prescriptions(prescription_query[:-2], presc_drug_query[:-2])
                        count = 0
                        prescription_query = "INSERT INTO bpsi_prescription VALUES "
                        presc_drug_query = "INSERT INTO bpsi_prescriptiondrug (drug, mode, box, dosage_per_unit, prescription_id) VALUES "

    def insert_locations(self, locations):
        Location.objects.bulk_create(locations)

    def insert_prescriptions(self, prescription_query, presc_drug_query):
        with connection.cursor() as cursor:
            cursor.execute(prescription_query)
            print("Prescriptions inserted")
            cursor.execute(presc_drug_query)
            print("Prescription drugs inserted")

    def handle(self, *args, **options):
        #self.process_locations(path)
        self.process_prescriptions(path)