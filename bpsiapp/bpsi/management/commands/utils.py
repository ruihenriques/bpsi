from bpsi.models import Location

correct_med_specialties = {
    "Cirurgia Plástica E Reconstrutiva E Estética": "Cirurgia Plástica Reconstrutiva E Estética",
    "Psiquiatria Da Infância E Adolescência": "Pedopsiquiatria",
    "Psiquiatria Infancia Adolesc": "Pedopsiquiatria",
    "Cirurgia Cardio-Torácica": "Cirurgia Cardiotorácica",
    "Clínica Geral": "Medicina Geral E Familiar",
    "Médico Interno": "Medicina Interna",
    "Ginecologia/Obstetrícia": "Ginecologia E Obstetrícia",
    "Ginecologia": "Ginecologia E Obstetrícia",
    "Obstetrícia": "Ginecologia E Obstetrícia",
    "Serviço Físico": "Medicina Física E Reabilitação",
    "Nao Especialistas": "Não Especialistas",
    "-1": "Desconhecida"
}

correct_municipality_names = {
    "Desconhecido": "-1", # Unknown municipality
    "Castanheira de Pêra": "Castanheira de Pera",
    "Vila da Praia da Vitória": "Praia da Vitória",
    "Freixo Espada à Cinta": "Freixo de Espada à Cinta",
    "Vila Velha de Rodão": "Vila Velha de Ródão",
    "Alfandega da Fé": "Alfândega da Fé"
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
    try:
        return correct_municipality_names[name]
    except KeyError:
        return name
    
def check_district_name(name):
    """The Municipality table only includes
    the district name, excluding the "Ilha" prefix"""
    if name == "Desconhecido":
        return "-1"
    if name == "Evora":
        return "Évora" 
    return name.replace("Ilha das ", "") \
               .replace("Ilha da ", "")  \
               .replace("Ilha de ", "")  \
               .replace("Ilha do ", "")  \
               .replace("Ilha ", "")

def insert_locations(locations):
    Location.objects.bulk_create(locations)