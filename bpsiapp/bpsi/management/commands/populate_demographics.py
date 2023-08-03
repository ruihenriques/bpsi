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
        try:
            return correct_municipality_names[name]
        except KeyError:
            pass
        split_name = name.split()[0]
        if split_name in ("Lagoa", "Calheta"):
            return split_name
        return name

    def process_nuts(self, file, municipalities, all_nuts3, all_nuts2):
        reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter=",")
        next(reader)
        districts = {}
        for row in reader:
            (nuts1, nuts2, nuts3, district, municipality) = row
            nuts1, nuts2 = self.check_nuts_name(nuts1), self.check_nuts_name(nuts2)
            municipalities.append(Municipality(name=self.check_municipality_name(municipality), district=district, nuts3_id=nuts3))
            if district not in districts:
                districts[district] = True
                municipalities.append(Municipality(name=None, district=district, nuts3_id=None))
            if nuts3 not in all_nuts3:
                all_nuts3[nuts3] = Nuts3(name=nuts3, nuts2_id=nuts2)
            if nuts2 not in all_nuts2:
                all_nuts2[nuts2] = Nuts2(name=nuts2, nuts1=nuts1)

    def process_demographics(self, file):
        reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter="\t")
        next(reader)
        next(reader)
        for row in reader:
            if row[0] == "Município":
                row[1] = self.check_municipality_name(row[1])
            # TODO
                    
    def insert_data(self, municipalities, nuts3, nuts2):
        with transaction.atomic():
            Nuts3.objects.bulk_create(nuts3.values())
            Nuts2.objects.bulk_create(nuts2.values())
            Municipality.objects.bulk_create(municipalities)
        
    def handle(self, *args, **options):
        municipalities, nuts3, nuts2 = [], {}, {}
        self.process_nuts(path + "nuts.csv", municipalities, nuts3, nuts2)
        # self.process_demographics(content, path + "pop.csv")
        self.insert_data(municipalities, nuts3, nuts2)