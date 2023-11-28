from bpsi.models import Location, Drug, DrugBox
from django.db import connection
from .utils import check_district_name, check_municipality_name, check_med_specialty_name, insert_locations
import csv
import os.path
import re

path = "/home/funky/tese/data/Prescricao_Dispensa/"

age_groups = {
    "[-18]": "0-17",
    "[18-29]": "18-29",
    "[30-39]": "30-39",
    "[40-49]": "40-49",
    "[50-59]": "50-59",
    "[60-69]": "60-69",
    "[70-79]": "70-79",
    "[+80]": "80+"
}

dosage_pattern = re.compile(r" [0-9]+ mg")

def populate_prescriptions(min_year, max_year, locations_dict, municipalities, municipalities_key_dict):

    print("Processing prescriptions...")
    
    # Write files to intermediate CSV files before loading them directly into the database
    presc_writer_file = f"{path}temp_prescriptions.csv"
    
    # The CSV files might have already been created;
    # in that case, we only need to check the locations (those are added through a query)
    csv_written = os.path.isfile(presc_writer_file)
    locations = []
    
    drug_dict = {drug: True for drug in Drug.objects.values_list("name", flat=True)}
    drug_box_dict = {box[1:]: box[0] for box in DrugBox.objects.values_list("id", "drug", "mode", "box", "dosage_per_unit")}
    missing_drug_boxes, part_disp_prescs, fully_disp_prescs = {}, {}, {}
    
    if locations_dict == {}:
        print("\tFetching locations...")
        # Get previously inserted locations
        locations_dict = {id: True for id in Location.objects.all().values_list("id", flat=True)}
        
    if not csv_written:
        presc_writer_fp = open(presc_writer_file, "w", encoding="utf-8")
        presc_writer = csv.writer(presc_writer_fp, delimiter="|")
        
    for year in range(min_year, max_year + 1):
        for week in range(1, 54):
            
            print(f"\tProcessing {'locations' if csv_written else 'prescriptions'} from {year}, week {week}...")
                
            try:
                reader = csv.reader(open(f"{path}{year}/{'w' if year < 2020 else 'W'}{str(week).zfill(2)}-{year}.txt", "r", encoding="utf-8"), delimiter="|")
            except FileNotFoundError:
                break # No more data for now
            
            next(reader) # Skip header
            
            for row in reader:
                
                if year < 2020:
                    if len(row) == 17:
                        (_, user_id, presc_id, location_id, district, municipality, age_group, gender, med_specialty, drug, \
                            drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty, regular_price, copayment) = row
                        regular_price, copayment = regular_price.replace(",", "."), copayment.replace(",", ".")
                    else:
                        # Some drugs may not have a price or copayment
                        (_, user_id, presc_id, location_id, district, municipality, age_group, gender, med_specialty, drug, \
                            drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty) = row
                        regular_price, copayment = None, None
                else:
                    if len(row) == 19:
                        (_, presc_id, _, med_specialty, user_id, gender, age_group, drug, drug_mode, drug_box, drug_dosage, \
                            prescribed_qty, _, location_id, municipality, _, dispensed_qty, regular_price, copayment) = row
                        regular_price, copayment = regular_price.replace(",", "."), copayment.replace(",", ".")
                    else:
                        # Some drugs may not have a price or copayment
                        (_, presc_id, _, med_specialty, user_id, gender, age_group, drug, drug_mode, drug_box, drug_dosage, \
                            prescribed_qty, _, location_id, municipality, _, dispensed_qty) = row
                        regular_price, copayment = None, None
                        
                age_group = age_groups[age_group] # Tweak age group string
                
                if drug == "Cloropromazina":
                    drug = "Clorpromazina"
                
                if drug not in drug_dict:
                    continue # Irrelevant drug
                
                if location_id not in locations_dict:
                    # Location not checked yet
                    locations_dict[location_id] = True
                    municipality = check_municipality_name(municipality)
                    
                    if year < 2020:
                        district = check_district_name(district)
                    else:
                        district = municipalities[municipality].district if municipality != "-1" else "-1"
                        if municipality == "Lagoa (Algarve)":
                            municipality = "Lagoa"
                        elif municipality == "Calheta (Açores)":
                            municipality = "Calheta"
                            
                    locations.append(Location(id=location_id, municipality_id=municipalities_key_dict[(municipality, district)]))
                    
                if csv_written:
                    continue
                
                # The rest of this code block is only relevant when the CSV files haven't been created yet
                    
                med_specialty = check_med_specialty_name(med_specialty)
                prescribed_qty, dispensed_qty = int(prescribed_qty), int(dispensed_qty)
                drug_mode = drug_mode.replace(", ", " - ")
                drug_box = drug_box.replace(" - ", " ") \
                                   .replace("1 unidade(s)", "1x") \
                                   .replace("28 unidade(s) 28 unidade(s)",  "28 unidade(s)") \
                                   .replace("Recipiente unidose", "Unidose") \
                                   .replace(" (6 comp. pêssego + 3 comp. amarelos + 1 comp. branco)", "") \
                                   .replace("Bisnaga", "Cânula")
                drug_box = dosage_pattern.sub("", drug_box)
                drug_dosage = drug_dosage.replace("(25 mg) + (100 mg) + (200 mg)", "25mg+100mg+200mg")
                    
                try:
                    drug_box_id = drug_box_dict[(drug, drug_mode, drug_box, drug_dosage)]
                    try:
                        # Accumulate all dispensed quantities for a given prescription
                        part_disp_prescs[(presc_id, drug_box_id)][10] += dispensed_qty
                        part_disp_prescs[(presc_id, drug_box_id)][11] += regular_price
                        part_disp_prescs[(presc_id, drug_box_id)][12] += copayment
                        
                        if part_disp_prescs[(presc_id, drug_box_id)][10] == part_disp_prescs[(presc_id, drug_box_id)][9]:
                            # All boxes have been dispensed
                            fully_disp_prescs[(presc_id, drug_box_id)] = part_disp_prescs[(presc_id, drug_box_id)]
                            del part_disp_prescs[(presc_id, drug_box_id)]
                    except KeyError:
                        if prescribed_qty == dispensed_qty:
                            fully_disp_prescs[(presc_id, drug_box_id)] = [presc_id, week, year, user_id, age_group, gender, location_id, med_specialty, drug_box_id, prescribed_qty, dispensed_qty, regular_price, copayment]
                        else:    
                            part_disp_prescs[(presc_id, drug_box_id)] = [presc_id, week, year, user_id, age_group, gender, location_id, med_specialty, drug_box_id, prescribed_qty, dispensed_qty, regular_price, copayment]
                
                except KeyError:
                    missing_drug_boxes[(drug, drug_mode, drug_box, drug_dosage)] = True
                
            if not csv_written:     
                print("\t\tWriting data to CSV...")
                write_prescriptions(fully_disp_prescs.values(), presc_writer)
                fully_disp_prescs = {}
                
    if not csv_written:
        write_prescriptions(part_disp_prescs.values(), presc_writer)
        presc_writer_fp.close()
        
        if len(missing_drug_boxes) > 0:
            print("New boxes found:")
            for box in missing_drug_boxes.keys():
                print("\t".join(box))
        
    insert_locations(locations)
    insert_prescriptions(presc_writer_file)
    return locations_dict

def write_prescriptions(prescriptions, presc_writer):
    presc_writer.writerows(prescriptions)

def insert_prescriptions(presc_writer_file):
    with connection.cursor() as cursor:
        print("\tInserting prescriptions...")
        cursor.copy_from(open(presc_writer_file, "r", encoding="utf-8"), "bpsi_prescription", sep="|", null="", columns=("prescription_id", "week", "year", "user_id", "age_group", "gender", "location_id", "med_specialty", "box_id", "prescribed_qty", "dispensed_qty", "regular_price", "copayment"))
        
def get_missing_drugs_and_boxes(min_year, max_year):
    
    drug_dict = {drug: True for drug in Drug.objects.values_list("name", flat=True)}
    drug_box_dict = {box[1:]: box[0] for box in DrugBox.objects.values_list("id", "drug", "mode", "box", "dosage_per_unit")}
    missing_drugs, missing_drug_boxes = {}, {}
    
    for year in range(min_year, max_year + 1):
        for week in range(1, 54):
                
            if year == 2023 and week == 36:
                break # No more data for now
                
            reader = csv.reader(open(f"{path}{year}/{'w' if year < 2020 else 'W'}{str(week).zfill(2)}-{year}.txt", "r", encoding="utf-8"), delimiter="|")
            next(reader) # Skip header
            
            for row in reader:
                
                if year < 2020:
                    drug, drug_mode, drug_box, drug_dosage = row[9:13]
                else:
                    drug, drug_mode, drug_box, drug_dosage = row[7:11]
                        
                if drug == "Cloropromazina":
                    drug = "Clorpromazina"
                    
                if drug not in drug_dict:
                    missing_drugs[drug] = True
                    
                drug_mode = drug_mode.replace(", ", " - ")
                drug_box = drug_box.replace(" - ", " ") \
                                   .replace("1 unidade(s)", "1x") \
                                   .replace("28 unidade(s) 28 unidade(s)",  "28 unidade(s)") \
                                   .replace("Recipiente unidose", "Unidose") \
                                   .replace(" (6 comp. pêssego + 3 comp. amarelos + 1 comp. branco)", "") \
                                   .replace("Bisnaga", "Cânula")
                drug_box = dosage_pattern.sub("", drug_box)
                drug_dosage = drug_dosage.replace("(25 mg) + (100 mg) + (200 mg)", "25mg+100mg+200mg")
                
                if (drug, drug_mode, drug_box, drug_dosage) not in drug_box_dict:
                    missing_drug_boxes[(drug, drug_mode, drug_box, drug_dosage)] = True
    
    if len(missing_drugs) > 0:
        print("New drugs found:")
        for drug in missing_drugs.keys():
            print(drug)
    
    if len(missing_drug_boxes) > 0:
        print("New boxes found:")
        for box in missing_drug_boxes.keys():
            print("\t".join(box))