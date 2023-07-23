import csv
from bpsi.models import Nuts1, Nuts2, Nuts3, Municipality
from django.db import transaction
from django.core.management.base import BaseCommand

path = "/home/funky/tese/data/Zonamento/"

class Command(BaseCommand):

    def check_nuts_name(self, name):
        return name if name[0].isupper() else name.capitalize()

    def check_municipality_name(self, name):
        if name == "Castanheira de Pêra":
            return "Castanheira de Pera"
        elif name == "Vila da Praia da Vitória":
            return "Praia da Vitória"
        split_name = name.split()[0]
        if split_name in ("Lagoa", "Calheta"):
            return split_name
        return name

    def process_nuts(self, content, file):
        reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter=",")
        next(reader)
        for row in reader:
            (nuts1, nuts2, nuts3, district, municipality) = row
            nuts1, nuts2, municipality = self.check_nuts_name(nuts1), self.check_nuts_name(nuts2), self.check_municipality_name(municipality)
            content["Município"][municipality] = [district, nuts3]
            content["NUTS III"][nuts3] = [nuts2]
            if nuts2 not in content["NUTS II"]:
                content["NUTS II"][nuts2] = [nuts1]
            if nuts1 not in content["NUTS I"]:
                content["NUTS I"][nuts1] = []

    def process_pop(self, content, file):
        reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter="\t")
        next(reader)
        next(reader)
        for row in reader:
            if row[0] == "Município":
                row[1] = self.check_municipality_name(row[1])
            content[row[0]][row[1]] += [row[2:]]
            print(content)
            # TODO: GET NEW POPULATION DATA, THE CURRENT DATA HAS OUT-OF-DATE REGIONS
                    
    def insert_data(self, content):
        all_nuts1, all_nuts2, all_nuts3 = {}, {}, {}
        with transaction.atomic():
            for nuts1 in content["NUTS I"]:
                all_nuts1[nuts1] = Nuts1.objects.get_or_create(name=nuts1)[0]
            for nuts2, info in content["NUTS II"].items():
                all_nuts2[nuts2] = Nuts2.objects.get_or_create(name=nuts2, nuts1=all_nuts1[info[0]])[0]
            for nuts3, info in content["NUTS III"].items():
                all_nuts3[nuts3] = Nuts3.objects.get_or_create(name=nuts3, nuts2=all_nuts2[info[0]])[0]
            for municipality, info in content["Município"].items():
                Municipality.objects.get_or_create(name=municipality, district=info[0], nuts3=all_nuts3[info[1]])
        
    def handle(self, *args, **options):
        content = {"Município": {}, "NUTS III": {}, "NUTS II": {}, "NUTS I": {}}
        self.process_nuts(content, path + "nuts.csv")
        # self.process_pop(content, path + "pop.csv")
        self.insert_data(content)