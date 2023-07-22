from unidecode import unidecode
import csv

path = "../../../data/Zonamento/"

def check_nuts_name(name):
    return name if name[0].isupper() else name.capitalize()

def check_municipality_name(name):
    if name == "Castanheira de Pêra":
        return "Castanheira de Pera"
    elif name == "Vila da Praia da Vitória":
        return "Praia da Vitória"
    split_name = name.split()[0]
    if split_name in ("Lagoa", "Calheta"):
        return split_name
    return name

def process_nuts(content, file):
    reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter=",")
    next(reader)
    for row in reader:
        (nuts1, nuts2, nuts3, district, municipality) = row
        nuts1, nuts2, municipality = check_nuts_name(nuts1), check_nuts_name(nuts2), check_municipality_name(municipality)
        content["Município"][municipality] = [district, nuts3]
        content["NUTS III"][nuts3] = [nuts2]
        if nuts2 not in content["NUTS II"]:
            content["NUTS II"][nuts2] = [nuts1]
        if nuts1 not in content["NUTS I"]:
            content["NUTS I"][nuts1] = []

def process_pop(content, file):
    reader = csv.reader(open(file, "r", encoding="utf-8"), delimiter="\t")
    next(reader)
    next(reader)
    for row in reader:
        if row[0] == "Município":
            row[1] = check_municipality_name(row[1])
        content[row[0]][row[1]] += [row[2:]]
        print(content)
        # TODO: GET NEW POPULATION DATA, THE CURRENT DATA HAS OUT-OF-DATE REGIONS
                

if __name__ == "__main__":
    content = {"Município": {}, "NUTS III": {}, "NUTS II": {}, "NUTS I": {}}
    process_nuts(content, path + "nuts.csv")
    print(content)
    process_pop(content, path + "municipality_population.txt")