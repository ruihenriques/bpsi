import csv
from bpsi.models import Location, User, Prescription, PrescriptionDrug, MedicalSpecialty
from django.db import transaction
from django.core.management.base import BaseCommand
import locale

path = "/home/funky/tese/data/Prescricao_Dispensa/"
min_year = 2016
max_year = 2019

class Command(BaseCommand):

    def process_prescriptions(self, users, locations, prescriptions, presc_drugs, folder):
        count = 0
        for year in range(min_year, max_year + 1):
            for week in range(1, 53):
                reader = csv.reader(open(f"{folder}{year}/w{str(week).zfill(2)}-{year}.txt", "r", encoding="utf-8"), delimiter="|")
                next(reader)
                for row in reader:
                    for attribute in row:
                        attribute.replace("\"", "")
                    if len(row) == 17:
                        (_, user, presc_id, location_id, _, municipality, age_group, gender, med_specialty, drug, \
                        drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty, regular_price, copayment) = row
                        regular_price, copayment = locale.atof(regular_price), locale.atof(copayment)
                    else:
                        (_, user, presc_id, location_id, _, municipality, age_group, gender, med_specialty, drug, \
                        drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty) = row
                        regular_price, copayment = None, None
                    med_specialty = med_specialty.title()
                    prescribed_qty, dispensed_qty = int(prescribed_qty), int(dispensed_qty)
                    if user not in users:
                        users[user] = (age_group, gender)
                    if location_id not in locations:
                        locations[location_id] = municipality
                    if presc_id not in prescriptions:
                        prescriptions[presc_id] = (user, week, year, location_id, med_specialty, prescribed_qty, dispensed_qty, regular_price, copayment)
                    presc_drugs.append((presc_id, drug, drug_mode, drug_box, drug_dosage))
                    count += 1
                    if count % 100000 == 0:
                        self.insert_data(users, locations, prescriptions, presc_drugs)
                        users, locations, prescriptions, presc_drugs = {}, {}, {}, []
                        print(f"Inserted {count} prescriptions")

    def insert_data(self, users, locations, prescriptions, presc_drugs):
        with transaction.atomic():
            for location, info in locations.items():
                Location.objects.get_or_create(name=location, municipality=info)
            for user, info in users.items():
                User.objects.get_or_create(id=user, age_group=info[0], gender=info[1])
            for presc_id, info in prescriptions.items():
                Prescription.objects.get_or_create(id=presc_id, user_id=info[0], week=info[1], year=info[2], 
                    pickup_location_id = info[3], med_specialty_id = info[4], prescribed_qty=info[5], dispensed_qty=info[6], \
                    regular_price=info[7], copayment=info[8])
            for presc_id, drug, mode, box, dosage in presc_drugs:
                PrescriptionDrug.objects.get_or_create(prescription_id=presc_id, drug=drug, mode=mode, box=box, dosage_per_unit=dosage)

    def handle(self, *args, **options):
        users, locations, prescriptions, presc_drugs = {}, {}, {}, []
        self.process_prescriptions(users, locations, prescriptions, presc_drugs, path)
        self.insert_data(users, locations, prescriptions, presc_drugs)