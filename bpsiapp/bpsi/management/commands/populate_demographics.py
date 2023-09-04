import csv
from bpsi.models import Nuts2, Nuts3, Municipality, MunicipalityPopulation
from django.db import transaction

path = "/home/funky/tese/data/Zonamento/"
correct_municipality_names = {
    "Castanheira de Pêra": "Castanheira de Pera",
    "Vila da Praia da Vitória": "Praia da Vitória",
    "Mêda": "Meda"
}
municipality_to_district = {}

def check_nuts_name(name):
    return name if name[0].isupper() else name.capitalize()

def check_municipality_name(name):
    try:
        return correct_municipality_names[name]
    except KeyError:
        pass
    split_name = name.split()[0]
    if split_name in ("Lagoa", "Calheta"):
        return split_name
    return name

def get_municipality_district(municipality, id):
    district = municipality_to_district[municipality]
    if district:
        return district
    match id:
        case "1500806":
            print("Faro")
            return "Faro"
        case "2004201" | "2004501":
            print("São Miguel")
            return "São Miguel"
        case "3003101":
            print("Madeira")
            return "Madeira"
        

def process_nuts(file):
    reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter=",")
    next(reader)
    municipalities, all_nuts3, all_nuts2, districts = [], {}, {}, {}
    for row in reader:
        (nuts1, nuts2, nuts3, district, municipality) = row
        nuts1, nuts2, municipality = check_nuts_name(nuts1), check_nuts_name(nuts2), check_municipality_name(municipality)
        municipalities.append(Municipality(name=municipality, district=district, nuts3_id=nuts3))        
        if municipality in municipality_to_district: # Two municipalities with the same name
            municipality_to_district[municipality] = None
        else:
            municipality_to_district[municipality] = district
        if district not in districts:
            districts[district] = True
            municipalities.append(Municipality(name="-1", district=district, nuts3_id="-1"))
        if nuts3 not in all_nuts3:
            all_nuts3[nuts3] = Nuts3(name=nuts3, nuts2_id=nuts2)
        if nuts2 not in all_nuts2:
            all_nuts2[nuts2] = Nuts2(name=nuts2, nuts1=nuts1)
    municipalities.append(Municipality(name="-1", district="-1", nuts3_id="-1"))
    all_nuts3["-1"] = Nuts3(name="-1", nuts2_id="-1")
    all_nuts2["-1"] = Nuts2(name="-1", nuts1="-1")
    
    return municipalities, all_nuts3, all_nuts2

def process_demographics(file, municipalities_pop):
    reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter=";")
    next(reader)
    next(reader)
    for row in reader:
        (year_aux, municipality, \
         _, _, _, male_15_to_19, \
         male_20_to_24, male_25_to_29, male_30_to_34, male_35_to_39, \
         male_40_to_44, male_45_to_49, male_50_to_54, male_55_to_59, \
         male_60_to_64, male_65_to_69, male_70_to_74, male_75_to_79, \
         male_80_to_84, male_85_plus, \
         _, _, _, female_15_to_19, \
         female_20_to_24, female_25_to_29, female_30_to_34, female_35_to_39, \
         female_40_to_44, female_45_to_49, female_50_to_54, female_55_to_59, \
         female_60_to_64, female_65_to_69, female_70_to_74, female_75_to_79, \
         female_80_to_84, female_85_plus) = row
        
        if year_aux:
            year = year_aux
        municipality = municipality.split()
        id, municipality = municipality[0][:-1], check_municipality_name(" ".join(municipality[1:]))
        district = get_municipality_district(municipality, id)
        
        male_18_to_19 = round(0.4 * int(male_15_to_19))
        male_18_to_29 = male_18_to_19 + int(male_20_to_24) + int(male_25_to_29)
        male_30_to_39 = int(male_30_to_34) + int(male_35_to_39)
        male_40_to_49 = int(male_40_to_44) + int(male_45_to_49)
        male_50_to_59 = int(male_50_to_54) + int(male_55_to_59)
        male_60_to_69 = int(male_60_to_64) + int(male_65_to_69)
        male_70_to_79 = int(male_70_to_74) + int(male_75_to_79)
        male_80_plus = int(male_80_to_84) + int(male_85_plus)
        
        female_18_to_19 = round(0.4 * int(female_15_to_19))
        female_18_to_29 = female_18_to_19 + int(female_20_to_24) + int(female_25_to_29)
        female_30_to_39 = int(female_30_to_34) + int(female_35_to_39)
        female_40_to_49 = int(female_40_to_44) + int(female_45_to_49)
        female_50_to_59 = int(female_50_to_54) + int(female_55_to_59)
        female_60_to_69 = int(female_60_to_64) + int(female_65_to_69)
        female_70_to_79 = int(female_70_to_74) + int(female_75_to_79)
        female_80_plus = int(female_80_to_84) + int(female_85_plus)
        
        municipalities_pop.append(MunicipalityPopulation(
            municipality=municipality, district=district, year=year,
            pop_male_18_to_29=male_18_to_29, pop_female_18_to_29=female_18_to_29,
            pop_male_30_to_39=male_30_to_39, pop_female_30_to_39=female_30_to_39,
            pop_male_40_to_49=male_40_to_49, pop_female_40_to_49=female_40_to_49,
            pop_male_50_to_59=male_50_to_59, pop_female_50_to_59=female_50_to_59,
            pop_male_60_to_69=male_60_to_69, pop_female_60_to_69=female_60_to_69,
            pop_male_70_to_79=male_70_to_79, pop_female_70_to_79=female_70_to_79,
            pop_male_80_plus=male_80_plus, pop_female_80_plus=female_80_plus
        ))
        
    return municipalities_pop
            
                
def insert_data(municipalities, nuts3, nuts2, municipalities_pop):
    with transaction.atomic():
        Nuts3.objects.bulk_create(nuts3.values())
        Nuts2.objects.bulk_create(nuts2.values())
        Municipality.objects.bulk_create(municipalities)
        MunicipalityPopulation.objects.bulk_create(municipalities_pop)
    
def populate_demographics():
    print("Processing demographics...")
    municipalities, nuts3, nuts2 = process_nuts(path + "nuts.csv")
    municipalities_pop = process_demographics(path + "demographics_2016_2019.csv", [])
    municipalities_pop = process_demographics(path + "demographics_2020_2022.csv", municipalities_pop)
    insert_data(municipalities, nuts3, nuts2, municipalities_pop)