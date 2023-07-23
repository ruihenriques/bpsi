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
            if drug == "Pirlindol":
                atc_code = "N06AX"
            drug_boxes.append([drug, mode, box, dosage_per_unit, total_dosage, ddds_package])
            if drug not in drugs:
                drugs[drug] = [atc_code, ddd]

    def process_drug_types(self, drugs, drug_types, file):
        reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter=",")
        next(reader)
        for row in reader:
            (drug, type, subtype, note) = row
            if drug.startswith("Clorodiazepóxido + Brometo"):
                continue
            drug, type, subtype = self.check_drug_name(drug), type.title(), subtype.title() if type != "benzodiazepina" else "Benzodiazepina"
            try:
                drugs[drug] += [subtype, note]
            except KeyError:
                drugs[drug] = [subtype, note]
            if subtype not in drug_types:
                drug_types[subtype] = type

    def insert_data(self, drug_boxes, drugs, drug_types):
        all_subtypes, all_drugs = {}, {}
        with transaction.atomic():
            for subtype, type in drug_types.items():
                all_subtypes[subtype] = DrugSubtype.objects.get_or_create(name=subtype, drug_type=type)[0]
            for drug, info in drugs.items():
                all_drugs[drug] = Drug.objects.get_or_create(name=drug, atc_code=info[0], drug_subtype=all_subtypes[info[2]], notes=info[3], ddd=info[1])[0]
            for drug_box in drug_boxes:
                DrugBox.objects.get_or_create(drug=all_drugs[drug_box[0]], mode=drug_box[1], box=drug_box[2], dosage_per_unit=drug_box[3], total_dosage=drug_box[4], ddds_per_box=drug_box[5])
        
    def handle(self, *args, **options):
        drug_boxes, drugs, drug_types = [], {}, {}
        self.process_drug_boxes(drug_boxes, drugs, path + "ddds.txt")
        self.process_drug_types(drugs, drug_types, path + "drug_class.txt")
        self.insert_data(drug_boxes, drugs, drug_types)