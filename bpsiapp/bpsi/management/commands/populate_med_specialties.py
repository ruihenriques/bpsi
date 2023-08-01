import csv
from bpsi.models import MedicalSpecialty, MedicalSpecialtyGroup
from django.db import transaction
from django.core.management.base import BaseCommand

path = "/home/funky/tese/data/Dominio/"

class Command(BaseCommand):

    def process_specialities(self, content, file):
        reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter=",")
        next(reader)
        for row in reader:
            (spec, spec_group, spec_major) = row
            content[0].append((spec, spec_group))
            content[1].append((spec_group, spec_major))

    def insert_data(self, content):
        spec_group_objects, spec_objects = [], []
        with transaction.atomic():
            for spec_group, spec_major in content[1]:
                spec_group_objects.append(MedicalSpecialtyGroup(name=spec_group, spec_major=spec_major))
            MedicalSpecialtyGroup.objects.bulk_create(spec_group_objects)
            for spec, spec_group in content[0]:
                spec_objects.append(MedicalSpecialty(name=spec, spec_group_id=spec_group))
            MedicalSpecialty.objects.bulk_create(spec_objects)
        
    def handle(self, *args, **options):
        content = [[], []]
        self.process_specialities(content, path + "specialty_group.txt")
        self.insert_data(content)