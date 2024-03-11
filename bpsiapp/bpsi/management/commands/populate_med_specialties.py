import csv
from bpsi.models import MedicalSpecialty

path = "/home/funky/tese/data/Dominio/"

def process_specialities(file, specialties):
    reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter=",")
    next(reader)
    specialties = []
    for row in reader:
        spec, spec_group, spec_major = row
        specialties.append(MedicalSpecialty(name=spec, spec_group=spec_group, spec_major=spec_major))
    MedicalSpecialty.objects.bulk_create(specialties)

def populate_med_specialties():
    print("Processing medical specialties...")
    process_specialities(path + "specialty_group.txt")