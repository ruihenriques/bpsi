import csv
from bpsi.models import Nuts2, Nuts3, Municipality
from django.db import transaction
from django.core.management.base import BaseCommand

path = "/home/funky/tese/data/Zonamento/"
correct_municipality_names = {
    "Castanheira de Pêra": "Castanheira de Pera",
    "Vila da Praia da Vitória": "Praia da Vitória",
    "Mêda": "Meda"
}

class Command(BaseCommand):

    def check_nuts_name(self, name):
        return name if name[0].isupper() else name.capitalize()

    def check_municipality_name(self, name):
        if "None" in name:
            return None
        try:
            return correct_municipality_names[name]
        except KeyError:
            pass
        split_name = name.split()[0]
        if split_name in ("Lagoa", "Calheta"):
            return split_name
        return name

    def process_nuts(self, content, file):
        reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter=",")
        next(reader)
        districts = set()
        for row in reader:
            (nuts1, nuts2, nuts3, district, municipality) = row
            districts.add(district)
            nuts1, nuts2 = self.check_nuts_name(nuts1), self.check_nuts_name(nuts2)
            content["Município"][municipality] = [district, nuts3]
            content["NUTS III"][nuts3] = [nuts2]
            if nuts2 not in content["NUTS II"]:
                content["NUTS II"][nuts2] = [nuts1]
        for district in districts:
            content["Município"]["None" + district] = [district, None]

    def process_demographics(self, content, file):
        reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter="\t")
        next(reader)
        next(reader)
        for row in reader:
            if row[0] == "Município":
                row[1] = self.check_municipality_name(row[1])
            content[row[0]][row[1]] += [row[2:]]
            # TODO: GET NEW POPULATION DATA, THE CURRENT DATA HAS OUT-OF-DATE REGIONS
                    
    def insert_data(self, content):
        nuts2_objects, nuts3_objects, municipality_objects = [], [], []
        with transaction.atomic():
            for nuts2, info in content["NUTS II"].items():
                nuts2_objects.append(Nuts2(name=nuts2, nuts1=info[0]))
            Nuts2.objects.bulk_create(nuts2_objects)
            for nuts3, info in content["NUTS III"].items():
                nuts3_objects.append(Nuts3(name=nuts3, nuts2_id=info[0]))
            Nuts3.objects.bulk_create(nuts3_objects)
            for municipality, info in content["Município"].items():
                municipality_objects.append(Municipality(name=self.check_municipality_name(municipality), district=info[0], nuts3_id=info[1]))
            Municipality.objects.bulk_create(municipality_objects)
        
    def handle(self, *args, **options):
        content = {"Município": {}, "NUTS III": {}, "NUTS II": {}}
        self.process_nuts(content, path + "nuts.csv")
        # self.process_demographics(content, path + "pop.csv")
        self.insert_data(content)