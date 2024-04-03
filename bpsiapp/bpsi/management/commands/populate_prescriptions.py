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
    presc_drug_boxes_file = f"{path}temp_presc_drug_boxes.csv"
    presc_info_file = f"{path}temp_presc_info.csv"
    disp_info_file = f"{path}disp_presc_info.csv"
    
    # The CSV files might have already been created;
    # in that case, we only need to check the locations (those are added through a query)
    csv_written = os.path.isfile(presc_drug_boxes_file) and os.path.isfile(presc_info_file) and os.path.isfile(disp_info_file)
    locations = []
    presc_info, disp_info = [], []
    found_presc_info = {}
    
    drug_dict = set(Drug.objects.values_list("name", flat=True))
    drug_box_dict = {box[1:]: box[0] for box in DrugBox.objects.values_list("id", "drug", "mode", "box", "dosage_per_unit")}
    missing_drug_boxes, partly_disp_drug_boxes, fully_disp_drug_boxes = {}, {}, {}
    
    if len(locations_dict) == 0:
        print("\tFetching locations...")
        # Get previously inserted locations
        locations_dict = set(Location.objects.all().values_list("id", flat=True))
        
    if not csv_written:
        presc_drug_boxes_fp = open(presc_drug_boxes_file, "w", encoding="utf-8")
        presc_info_fp = open(presc_info_file, "w", encoding="utf-8")
        disp_info_fp = open(disp_info_file, "w", encoding="utf-8")
        
        presc_drug_boxes_csv = csv.writer(presc_drug_boxes_fp, delimiter="|")
        presc_info_csv = csv.writer(presc_info_fp, delimiter="|")
        disp_info_csv = csv.writer(disp_info_fp, delimiter="|")
        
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
                        _, user_id, presc_id, location_id, district, municipality, age_group, gender, med_specialty, drug, \
                           drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty, regular_price, copayment = row
                        regular_price, copayment = regular_price.replace(",", "."), copayment.replace(",", ".")
                    else:
                        # Some drugs may not have a price or copayment
                        _, user_id, presc_id, location_id, district, municipality, age_group, gender, med_specialty, drug, \
                           drug_mode, drug_box, drug_dosage, prescribed_qty, dispensed_qty = row
                        regular_price, copayment = 0, 0
                else:
                    if len(row) == 19:
                        _, presc_id, _, med_specialty, user_id, gender, age_group, drug, drug_mode, drug_box, drug_dosage, \
                           prescribed_qty, _, location_id, municipality, _, dispensed_qty, regular_price, copayment = row
                        regular_price, copayment = regular_price.replace(",", "."), copayment.replace(",", ".")
                    else:
                        # Some drugs may not have a price or copayment
                        _, presc_id, _, med_specialty, user_id, gender, age_group, drug, drug_mode, drug_box, drug_dosage, \
                           prescribed_qty, _, location_id, municipality, _, dispensed_qty = row
                        regular_price, copayment = 0, 0
                        
                age_group = age_groups[age_group] # Tweak age group string
                
                if drug == "Cloropromazina":
                    drug = "Clorpromazina"
                elif drug == "Ácido valpróico":
                    drug = "Ácido valproico"
                
                if drug not in drug_dict:
                    print("Missing drug:", drug)
                
                if location_id not in locations_dict:
                    # Location not checked yet
                    locations_dict.add(location_id)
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
                
                # TODO: REMOVE THIS FOR FINAL RESULTS!!!!!!!!!!!!!
                #if district != "Lisboa":
                #    continue
                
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
                regular_price, copayment = float(regular_price), float(copayment)
                
                try:
                    drug_box_id = drug_box_dict[(drug, drug_mode, drug_box, drug_dosage)]
                    try:
                        # Accumulate all dispensed quantities for a given prescription
                        partly_disp_drug_boxes[(presc_id, drug_box_id)][-3] += dispensed_qty
                        partly_disp_drug_boxes[(presc_id, drug_box_id)][-2] += regular_price
                        partly_disp_drug_boxes[(presc_id, drug_box_id)][-1] += copayment
                        
                        if partly_disp_drug_boxes[(presc_id, drug_box_id)][-3] == partly_disp_drug_boxes[(presc_id, drug_box_id)][-4]:
                            # All boxes have been dispensed
                            fully_disp_drug_boxes[(presc_id, drug_box_id)] = partly_disp_drug_boxes[(presc_id, drug_box_id)]
                            del partly_disp_drug_boxes[(presc_id, drug_box_id)]
                    except KeyError:
                        if presc_id not in found_presc_info:
                            found_presc_info[presc_id] = 1
                            presc_info.append([presc_id, week, year, user_id, age_group, gender, location_id, med_specialty])
                        else:
                            found_presc_info[presc_id] += 1
                        presc_array = fully_disp_drug_boxes if prescribed_qty == dispensed_qty else partly_disp_drug_boxes
                        presc_array[(presc_id, drug_box_id)] = [presc_id, drug_box_id, prescribed_qty, dispensed_qty, regular_price, copayment]
                
                except KeyError:
                    missing_drug_boxes[(drug, drug_mode, drug_box, drug_dosage)] = True
                    
                if year >= 2020:
                    disp_info.append([presc_id, presc_id + str(found_presc_info[presc_id]), week, year, user_id, age_group, gender, location_id, med_specialty,
                                  drug_box_id, dispensed_qty, regular_price, copayment])
                
            if not csv_written:     
                print("\t\tWriting data to CSV...")
                presc_info_csv.writerows(presc_info)
                presc_drug_boxes_csv.writerows(fully_disp_drug_boxes.values())
                if year >= 2020:
                    disp_info_csv.writerows(disp_info)
                    disp_info = []
                presc_info = []
                fully_disp_drug_boxes = {}
                
    if not csv_written:
        presc_drug_boxes_csv.writerows(partly_disp_drug_boxes.values())
        presc_drug_boxes_fp.close()
        presc_info_fp.close()
        disp_info_fp.close()
        
        if len(missing_drug_boxes) > 0:
            print("New boxes found:")
            for box in missing_drug_boxes.keys():
                print("\t".join(box))
        
    insert_locations(locations)
    insert_prescriptions(presc_info_file, presc_drug_boxes_file, disp_info_file)
    return locations_dict


def insert_prescriptions(presc_info_file, presc_drug_boxes_file, disp_info_file):
    with connection.cursor() as cursor:
        print("\tInserting prescriptions...")
        cursor.copy_from(open(presc_info_file, "r", encoding="utf-8"), "bpsi_prescriptioninfo", sep="|", null="", columns=("prescription_id", "week", "year", "user_id", "age_group", "gender", "location_id", "med_specialty"))
        print("\tInserting prescribed drug boxes...")
        cursor.copy_from(open(presc_drug_boxes_file, "r", encoding="utf-8"), "bpsi_prescriptiondrugbox", sep="|", null="", columns=("prescription_id", "box_id", "prescribed_qty", "dispensed_qty", "regular_price", "copayment"))
        print("\tInserting dispensations...")
        cursor.copy_from(open(disp_info_file, "r", encoding="utf-8"), "bpsi_dispensationinfo", sep="|", null="", columns=("prescription_id", "dispensation_id", "week", "year", "user_id", "age_group", "gender", "location_id", "med_specialty", "box_id", "dispensed_qty", "regular_price", "copayment"))
        
def get_missing_drugs_and_boxes(min_year, max_year):
    
    drug_dict = set(Drug.objects.values_list("name", flat=True))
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
                elif drug == "Ácido valpróico":
                    drug = "Ácido vaproico"
                    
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
        for drug in sorted(missing_drugs.keys()):
            print(drug)
    
    if len(missing_drug_boxes) > 0:
        print("New boxes found:")
        for box in sorted(missing_drug_boxes.keys()):
            print("\t".join(box))