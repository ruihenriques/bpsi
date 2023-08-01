import csv
from bpsi.models import Drug, DrugSubtype, DrugBox
from django.db import transaction
from django.core.management.base import BaseCommand

path = "/home/funky/tese/data/Dominio/"

class Command(BaseCommand):

    def check_drug_name(self, drug):
        return "Clorpromazina" if drug == "Cloropromazina" else drug

    def process_drug_boxes(self, drug_boxes, drugs, file):
        reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter="\t")
        next(reader)
        for row in reader:
            (drug, mode, box, dosage_per_unit, total_dosage, atc_code, ddd, ddds_package) = row
            drug = self.check_drug_name(drug)
            atc_code = "N06AX" if drug == "Pirlindol" else atc_code.strip() # Found this ATC code online, must confirm 
            drug_boxes.append([drug, mode, box, dosage_per_unit, total_dosage, ddds_package])
            if drug not in drugs:
                drugs[drug] = [atc_code, ddd]

    def process_drug_types(self, drugs, drug_types, file):
        reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter=",")
        next(reader)
        for row in reader:
            (drug, type, subtype, note) = row
            if drug.startswith("Clorodiazepóxido + Brometo"):
                continue # No information about this drug
            drug, type, subtype = self.check_drug_name(drug), type.title(), subtype.title() if type != "benzodiazepina" else "Benzodiazepina"
            try:
                drugs[drug] = [subtype, note] + drugs[drug]
            except KeyError:
                drugs[drug] = [subtype, note]
            if subtype not in drug_types:
                drug_types[subtype] = type

    def insert_data(self, drug_boxes, drugs, drug_types):
        drug_subtype_objects, drug_objects, drug_box_objects = [], [], []
        with transaction.atomic():
            for subtype, type in drug_types.items():
                drug_subtype_objects.append(DrugSubtype(name=subtype, drug_type=type))
            DrugSubtype.objects.bulk_create(drug_subtype_objects)
            for drug, info in drugs.items():
                drug_objects.append(Drug(name=drug, atc_code=info[2], drug_subtype_id=info[0], notes=info[1], ddd=info[3]))
            Drug.objects.bulk_create(drug_objects)
            for drug_box in drug_boxes:
                drug_box_objects.append(DrugBox(drug_id=drug_box[0], mode=drug_box[1], box=drug_box[2], dosage_per_unit=drug_box[3], total_dosage=drug_box[4], ddds_per_box=drug_box[5]))
            DrugBox.objects.bulk_create(drug_box_objects)
                
    def handle(self, *args, **options):
        drug_boxes, drugs, drug_types = [], {}, {}
        self.process_drug_boxes(drug_boxes, drugs, path + "ddds.txt")
        self.process_drug_types(drugs, drug_types, path + "drug_class.txt")
        self.insert_data(drug_boxes, drugs, drug_types)