from bpsi.models import Location
from django.db import connection
from .utils import check_district_name, check_municipality_name, insert_locations
import csv
import os.path

path = "/home/funky/tese/data/Contactos_"

def populate_appointment_contacts(min_year, max_year, locations_dict):
    print("Processing appointment contacts")
    return populate_contacts_table(path + "CONsulta/", "bpsi_appointmentcontact", min_year, max_year, 2, "CON", locations_dict)

def populate_primary_healthcare_contacts(min_year, max_year, locations_dict):
    print("Processing primary healthcare contacts")
    return populate_contacts_table(path + "CuidadosSaudePrimarios/", "bpsi_primaryhealthcarecontact", min_year, max_year, 2, "CSP", locations_dict)

def populate_emergency_contacts(min_year, max_year, locations_dict):
    print("Processing emergency contacts")
    return populate_contacts_table(path + "URGencia/", "bpsi_emergencycontact", min_year, max_year, 2, "URG", locations_dict)

def populate_hospitalisation_contacts(min_year, max_year, locations_dict):
    print("Processing hospitalisation contacts")
    return populate_contacts_table(path + "INTernamento/", "bpsi_hospitalisationcontact", min_year, max_year, 1, "INT", locations_dict)

def fetch_locations(locations, locations_dict, min_year, max_year, yearly_divs, file_id, csv_written):
    
    return locations, locations_dict

def populate_contacts_table(path, table_name, min_year, max_year, yearly_divs, file_id, locations_dict):
    locations, contacts_dict = [], {}
    writer_file = f"{path}temp.csv"
    csv_written = os.path.isfile(writer_file)
    if locations_dict == {}:
        print("Fetching locations...")
        locations_dict = {id: True for id in Location.objects.all().values_list("id", flat=True)}
    if csv_written: # This is useless if we are going to read from the CSVs afterwards
        for year in range(min_year, max_year + 1):
            for sem in range(1, yearly_divs + 1):
                print(f"Processing contacts from {year}" + f", semester {sem}" if yearly_divs == 2 else "")
                yearly_div_id = f"S{sem}_" if yearly_divs == 2 else ""
                reader = csv.reader(open(f"{path}{yearly_div_id}{file_id}_{year}.txt", "r", encoding="utf-8"), delimiter="|")
                next(reader) # Skip header
                for row in reader:
                    location_id = row[2]
                    if location_id not in locations_dict:
                        # Location not checked yet
                        locations_dict[location_id] = True
                        district = check_district_name(row[4])
                        municipality = check_municipality_name(row[3])
                        locations.append(Location(id=location_id, municipality=municipality, district=district))
    else:
        writer_fp = open(writer_file, "w", encoding="utf-8")
        writer = csv.writer(writer_fp, delimiter="|")
        for year in range(min_year, max_year + 1):
            for sem in range(1, yearly_divs + 1):
                print(f"Processing contacts from {year}" + f", semester {sem}" if yearly_divs == 2 else "")
                yearly_div_id = f"S{sem}_" if yearly_divs == 2 else ""
                contacts = []
                reader = csv.reader(open(f"{path}{yearly_div_id}{file_id}_{year}.txt", "r", encoding="utf-8"), delimiter="|")
                next(reader) # Skip header
                for row in reader:
                    (user_id, date, location_id, municipality, district) = row
                    if user_id + date in contacts_dict:
                        continue # Filter out duplicates
                    contacts_dict[user_id + date] = True
                    if location_id not in locations_dict:
                        # Location not checked yet
                        locations_dict[location_id] = True
                        district = check_district_name(district)
                        municipality = check_municipality_name(municipality)
                        locations.append(Location(id=location_id, municipality=municipality, district=district))
                    contacts.append((user_id, date, location_id))
                writer.writerows(contacts)
        writer_fp.close()
    print("Writing data to database...")
    with connection.cursor() as cursor:
        cursor.copy_from(open(writer_file, "r", encoding="utf-8"), table_name, sep="|", null="", columns=("user", "date", "location_id"))
    insert_locations(locations)
    return locations_dict