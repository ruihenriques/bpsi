import csv
from bpsi.models import Location, Prescription, PrescriptionDrug
from django.db.utils import OperationalError, IntegrityError
from django.core.management.base import BaseCommand
import locale
import multiprocessing
import time

locale.setlocale(locale.LC_ALL, "")
path = "/home/funky/tese/data/Prescricao_Dispensa/"
min_year = 2016
max_year = 2019
psych_drugs = ["Escitalopram", "Brotizolam", "Diazepam", "Paroxetina", "Sertralina", "Haloperidol", "Trazodona", "Amitriptilina", "Fluoxetina", "Lorazepam", "Bromazepam", "Midazolam", "Clorazepato dipotássico", "Alprazolam", "Flurazepam", "Levomepromazina", "Clobazam", "Quetiapina", "Olanzapina", "Mirtazapina", "Sulpirida", "Fluvoxamina", "Cloxazolam", "Oxazepam", "Tiaprida", "Venlafaxina", "Mexazolam", "Clomipramina", "Amissulprida", "Temazepam", "Maprotilina", "Dosulepina", "Estazolam", "Risperidona", "Ciamemazina", "Citalopram", "Duloxetina", "Aripiprazol", "Loprazolam", "Cetazolam", "Imipramina", "Vortioxetina", "Clorodiazepóxido", "Melperona", "Clorpromazina", "Moclobemida", "Nortriptilina", "Zuclopentixol", "Paliperidona", "Trimipramina", "Zotepina", "Flupentixol", "Milnaciprano", "Ziprasidona", "Reboxetina", "Pimozida", "Pirlindol", "Prazepam", "Mianserina", "Triazolam", "Flufenazina"]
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

    def process_prescriptions(self, folder, year, first_week):
        locations_list, prescriptions_list = [], []
        count = 0
        for week in range(first_week, first_week + 26 + (first_week == 1)):
            locations, prescriptions, presc_drugs = [], [], []
            print(f"Processing prescriptions from {year}, week {week}")
            reader = csv.reader(open(f"{folder}{year}/w{str(week).zfill(2)}-{year}.txt", "r", encoding="utf-8"), delimiter="|")
            next(reader)
            for row in reader:
                count += 1
                for attribute in row:
                    attribute.replace("\"", "")
                if len(row) == 17:
                    (_, user, presc_id, location_id, district, municipality, age_group, gender, med_specialty, drug, \
                    drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty, regular_price, copayment) = row
                    regular_price, copayment = locale.atof(regular_price), locale.atof(copayment)
                else:
                    # Some drugs may not have a price or copayment
                    (_, user, presc_id, location_id, district, municipality, age_group, gender, med_specialty, drug, \
                    drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty) = row
                    regular_price, copayment = None, None
                district = self.check_district_name(district)
                municipality = self.check_municipality_name(municipality)
                med_specialty = self.check_med_specialty_name(med_specialty)
                prescribed_qty, dispensed_qty = int(prescribed_qty), int(dispensed_qty)
                drug_mode = drug_mode.replace(", ", " - ")
                drug_box = drug_box.replace(" - ", " ") \
                                   .replace("1 unidade(s)", "1x") \
                                   .replace("Recipiente unidose", "Unidose") \
                                   .replace(" (6 comp. pêssego + 3 comp. amarelos + 1 comp. branco)", "")
                drug_dosage = drug_dosage.replace("(25 mg) + (100 mg) + (200 mg)", "25mg+100mg+200mg")
                if drug not in psych_drugs:
                    continue # Irrelevant drugs
                if drug == "Cloropromazina":
                    drug = "Clorpromazina"
                if location_id not in locations_list:
                    locations_list.append(location_id)
                    locations.append(Location(id=location_id, municipality=municipality, district=district))
                if presc_id not in prescriptions_list:
                    prescriptions_list.append(presc_id)
                    prescriptions.append(Prescription(id=presc_id, user=user, week=week, year=year, 
                        pickup_location_id=location_id, med_specialty_id=med_specialty, prescribed_qty=prescribed_qty, dispensed_qty=dispensed_qty, \
                        regular_price=regular_price, copayment=copayment, age_group=age_group, gender=gender))
                presc_drugs.append(PrescriptionDrug(prescription_id=presc_id, drug=drug, mode=drug_mode, box=drug_box, dosage_per_unit=drug_dosage))
                count += 1
                if count % 25000 == 0:
                    self.insert_data(locations, prescriptions, presc_drugs)
                    locations, prescriptions, presc_drugs = [], [], []

    def insert_data(self, locations, prescriptions, presc_drugs):
        for location in locations:
            try:
                location.save()
            except IntegrityError:
                pass
        Prescription.objects.bulk_create(prescriptions)
        PrescriptionDrug.objects.bulk_create(presc_drugs)

    def parallel_insert_data(self, locations, prescriptions, presc_drugs, year, week):
        while True:
            try:
                self.insert_data(locations, prescriptions, presc_drugs)
                return
            except OperationalError:
                print(year, week, "Retrying...")
                time.sleep(0.5)
            except Exception as e:
                print(e, "FAILED IN YEAR:", year, "WEEK:", week)
                exit()

    def handle(self, *args, **options):
        jobs = []
        for i in range(8):
            p = multiprocessing.Process(target=self.process_prescriptions, args=(path, min_year + i // 2, 27 * (i % 2) + 1))
            jobs.append(p)
            p.start()
        for p in jobs:
            p.join()