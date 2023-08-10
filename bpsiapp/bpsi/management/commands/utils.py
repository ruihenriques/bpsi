from bpsi.models import Location

correct_med_specialties = {
    "Cirurgia Plástica Reconstrutiva E Estética": "Plástica E Reconstrutiva",
    "Cirurgia Plástica E Reconstrutiva E Estética": "Plástica E Reconstrutiva",
    "Psiquiatria Da Infância E Adolescência": "Psiquiatria Infancia Adolesc",
    "Cirurgia Cardio-Torácica": "Cirurgia Cardiotorácica",
    "Nao Especialistas": "-1"
}

correct_municipality_names = {
    "Castanheira de Pêra": "Castanheira de Pera",
    "Vila da Praia da Vitória": "Praia da Vitória",
}

def check_med_specialty_name(name):
    name = name.title()
    if "Infecciologia" in name:
        return "Infecciologia"
    try:
        return correct_med_specialties[name]
    except KeyError:
        return name
    
def check_municipality_name(name):
    if name in ("-1", "Desconhecido"): # Unknown municipality
        return None
    try:
        return correct_municipality_names[name]
    except KeyError:
        return name
    
def check_district_name(name):
    """Municipality database only includes
    the district name, excluding the "Ilha" prefix"""
    if name == "Desconhecido":
        return None
    if name == "Evora":
        return "Évora" 
    return name.replace("Ilha das ", "") \
               .replace("Ilha da ", "")  \
               .replace("Ilha de ", "")  \
               .replace("Ilha do ", "")  \
               .replace("Ilha ", "")

def insert_locations(locations):
    Location.objects.bulk_create(locations)