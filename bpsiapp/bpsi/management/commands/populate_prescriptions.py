import csv
from bpsi.models import Location, User, Prescription, PrescriptionDrug
from django.db import transaction
from django.core.management.base import BaseCommand

path = "/home/funky/tese/data/Prescricao_Dispensa/"
min_year = 2016
max_year = 2019

class Command(BaseCommand):

    def process_prescriptions(self, users, locations, folder):
        for year in range(min_year, max_year + 1):
            for week in range(1, 53):
                reader = csv.reader(open(f"{folder}/{year}/w{week.zfill(2)}{year}.txt", "r", encoding="utf-8"), delimiter="|")
                next(reader)
                for row in reader:
                    (_, user, presc_id, location_id, _, municipality, age_group, gender, med_speciality, drug, \
                     drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty, regular_price, copayment) = row
                    pass # TODO: Finish this
                    
    def insert_data(self, users, locations):
        all_users, all_locations = {}, {}
        with transaction.atomic():
            for location, info in locations.items():
                all_locations[location] = Location.objects.get_or_create(name=location, municipality=info)[0]
            for user, info in users.items():
                all_users[user] = User.objects.get_or_create(id=user, age_group=info[0], gender=info[1])[0]
            # TODO: Add prescriptions and prescription drugs

    def handle(self, *args, **options):
        users, locations = {}, {}
        self.process_prescriptions(users, locations, path)
        self.insert_data(users, locations)