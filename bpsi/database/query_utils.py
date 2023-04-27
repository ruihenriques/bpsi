'''
@info service layer for retrieving data from the database
@author Rui Henriques
@version 1.0
'''

from bpsi.database import db_connection, db_records

def get_specialties(db_psi):
    return db_psi.get_table_from_query("select * from specialty")['specialty'].tolist()

def get_municipalities(db_psi):
    return db_psi.get_table_from_query("select name from municipality_density")['name'].tolist()

def get_districts(db_psi):
    return db_psi.get_table_from_query("select name from district_density")['name'].tolist()

def get_drugs(db_psi):
    return db_psi.get_table_from_query("select drug from drug_class")['drug'].tolist()

def get_drug_classes(db_psi):
    efficiency = True
    if efficiency: return ["antidepressivo","antipsicotico","psicotropico",'outros']
    return db_psi.get_table_from_query("select distinct(type) from drug_class")['type'].tolist()

def get_ages(db_psi):
    efficiency = True
    if efficiency: return ["[18-29]","[30-39]","[40-49]","[50-59]","[60-69]","[70-79]","[+80]"]
    return db_psi.get_table_from_query("select distinct(age) from users")['age'].tolist()

def get_record_types():
    return list(db_records.types.keys())

def get_record_type(val):
    return db_records.types[val].lower()

def get_record_locations(db_psi):
    return db_psi.get_table_from_query("select distinct(local_id) from locals")['local_id'].tolist()
    
if __name__ == '__main__':
    db_psi = db_connection.Database()
    print(get_drugs(db_psi))
