import csv
from bpsi.models import MedicalSpecialty, MedicalSpecialtyGroup
from django.db import transaction
from django.core.management.base import BaseCommand

path = "/home/funky/tese/data/Dominio/"

class Command(BaseCommand):

    def process_specialities(self, file, spec_groups, specialties):
        reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter=",")
        next(reader)
        for row in reader:
            (spec, spec_group, spec_major) = row
            if spec_group not in spec_groups:
                spec_groups[spec_group] = MedicalSpecialtyGroup(name=spec_group, spec_major=spec_major)
            specialties.append(MedicalSpecialty(name=spec, spec_group_id=spec_group))

    def insert_data(self, spec_groups, specialties):
        with transaction.atomic():
            MedicalSpecialtyGroup.objects.bulk_create(spec_groups.values())
            MedicalSpecialty.objects.bulk_create(specialties)
        
    def handle(self, *args, **options):
        spec_groups, specialties = {}, []
        self.process_specialities(path + "specialty_group.txt", spec_groups, specialties)
        self.insert_data(spec_groups, specialties)