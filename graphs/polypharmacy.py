import numpy as np
import operator
from functools import reduce
from utils import request_data
from multiprocessing import Pool
from itertools import chain, combinations

root_url = "http://localhost:8000/bpsi"
limit = 5 * 10**5

#test_data = [{"user_id": 1, "dispensations": [
#    '1, 1, 2020, 1, 477, "Ácido valpróico", 1, "Psiquiatria", "Barreiro", "Setúbal", "M", "60-69"',
#    '2, 2, 2020, 3, 470, "Ácido valpróico", 2, "Neurologia", "Moita", "Setúbal", "M", "70-79"',
#    '2, 3, 2020, 9, 473, "Ácido valpróico", 2, "Neurologia", "Moita", "Setúbal", "M", "70-79"',
#    '3, 4, 2020, 14, 263, "Alprazolam", 2, "Cardiologia", "Setúbal", "Setúbal", "M", "70-79"',
#    '3, 5, 2020, 17, 135, "Alprazolam", 2, "Cardiologia", "Setúbal", "Setúbal", "M", "70-79"',
#    '3, 6, 2020, 19, 135, "Alprazolam", 2, "Cardiologia", "Setúbal", "Setúbal", "M", "70-79"',
#    '4, 7, 2020, 23, 121, "Bromazepam", 2, "Neurologia", "Seixal", "Setúbal", "M", "70-79"',
#]}]

def year_and_week_to_week(year, week):
    return (year - 2020) * 53 + week

def week_to_year_and_week(week):
    return 2020 + (week - 1) // 53, (week - 1) % 53 + 1

def calculate_estimated_period_of_exposure(args):
    drug_box_epe, drug_box, quantile = args
    print("Calculating EPE for drug box", drug_box)
    
    if len(drug_box_epe) == 1:
        result = list(drug_box_epe.values())[0][0][0]
    else:
        result = list(reduce(operator.add, [x[0] for x in drug_box_epe.values()]))
        if len(result) > 0:
            result = round(np.quantile(result, quantile))
        else:
            result = 0
            
    return drug_box, quantile, result

def add_estimated_periods_of_exposure(quantile):
        
    # Drug -> User -> [epe[], current week, last quantity]
    epe = {}
    count = 0
    
    while True:
        
        print(f"Fetching from {count + 1} to {count + limit}")
        disps = request_data(root_url + "/dispensations/basic", json={"offset": count, "limit": limit})
        
        for pair in disps:
            user_id = pair["user_id"]
            disps_info = pair["dispensations"]
            
            for disp in disps_info:
                year, week, drug_box, quantity = eval(disp)
                week = year_and_week_to_week(year, week)
                
                if drug_box not in epe:
                    epe[drug_box] = {}
                    
                if user_id not in epe[drug_box]:
                    epe[drug_box][user_id] = [[], week, quantity]
                elif epe[drug_box][user_id][1] == week:
                    epe[drug_box][user_id][2] += quantity
                else:
                    period = (week - epe[drug_box][user_id][1]) / epe[drug_box][user_id][2]
                    if period > 26:
                        continue # Ignore dispensations with a gap longer than 26 weeks (half a year)
                    epe[drug_box][user_id][0].append(period)
                    epe[drug_box][user_id][1] = week
                    epe[drug_box][user_id][2] = quantity
            
        if len(disps) < limit:
            break
        
        count += limit
        
    print("Fetched")
    with Pool() as pool:
        periods = pool.map(calculate_estimated_period_of_exposure, [(epe[drug_box], drug_box, quantile) for drug_box in epe])
    
    request_data(root_url + "/epe/add", json={"periods": periods})

def get_estimated_periods_of_exposure(quantile):
    periods = request_data(root_url + "/epe/get", json={"quantile": quantile})
    result = {}
    
    for period in periods:
        box_id = period.pop("box_id")
        result[box_id] = period
    
    return result
        
def get_subsets(iterable, min_len=1):
    s = list(iterable)
    return list(frozenset(x) for x in chain.from_iterable(combinations(s, r) for r in range(min_len, len(s)+1)))

def add_overlap(overlaps, drug_set, week_disps):
    for el in drug_set:
        for disp in week_disps[el]:
            overlaps[drug_set][2].add(disp[0])
            overlaps[drug_set][3].add(disp[1])
            overlaps[drug_set][4].add(disp[2])

def add_if_polypharmacy(occurences, overlaps, min_week_overlap, municipalities, med_specialties):
    # The remaining combinations are no longer active
    # Keep those related to polypharmacy 
    for k, v in overlaps.items():
        if v[0] + 1 >= min_week_overlap:
            municipality, district = v[1][-2:]
            nuts3, nuts2, nuts1 = municipalities[(municipality, district)]
            presc_ids = sorted(list(v[2]))
            disp_ids = sorted(list(v[3]))
            occ_med_specialties = v[4]
            spec_info = [med_specialties[x] for x in occ_med_specialties]
            spec_majors = sorted(list(x[0] for x in spec_info))
            spec_groups = sorted(list(x[1] for x in spec_info))
            occ_med_specialties = sorted(list(occ_med_specialties))
            occurence = v[1] + [nuts3, nuts2, nuts1, sorted(list(k)), presc_ids, disp_ids, occ_med_specialties, spec_groups, spec_majors]
            occurences.append(occurence)

def add_overlaps(occurences, drug_set, overlaps, week_disps, first_info, min_week_overlap, municipalities, med_specialties):
    new_overlaps = {}
    drug_subsets = get_subsets(drug_set, min_len=2)
    
    for drug_subset in drug_subsets:
        
        if drug_subset not in overlaps:
            continue
        
        # Extract the active combinations
        # and add them a week in the overlap period
        # as well as any new information
        new_overlaps[drug_subset] = overlaps[drug_subset]
        del overlaps[drug_subset]
        
        new_overlaps[drug_subset][0] += 1
        add_overlap(new_overlaps, drug_subset, week_disps)
                    
    # Add new overlap if it does not exist yet
    if drug_set not in new_overlaps:
        
        # week_count, [user_id, gender, age_group, municipality, district]
        # presc_ids, disp_ids, med_specialties
        new_overlaps[drug_set] = [1, first_info, set(), set(), set()]
        add_overlap(new_overlaps, drug_set, week_disps)
    
    # Process overlaps that have been interrupted
    add_if_polypharmacy(occurences, overlaps, min_week_overlap, municipalities, med_specialties)
    return new_overlaps

def transform_municipality_data(data):
    return {tuple(info[:2]): info[2:] for info in data}
    
def get_polypharmacy_info(quantile=0.75, min_week_overlap=8):
    
    epe = get_estimated_periods_of_exposure(quantile)
    
    if epe == {}:
        print("Calculating EPE...")
        add_estimated_periods_of_exposure(quantile=quantile)
        epe = get_estimated_periods_of_exposure(quantile)   
        
    total_occurrences = {} # User -> Occurences
    same_class_occurrences = {} # Class -> User -> Occurences
    multi_class_occurrences = {} # User -> Occurences (classes only)
    
    drugs = request_data(root_url + "/drugs") # drug -> (class, subclass) TODO: Get from DB
    municipalities = transform_municipality_data(request_data(root_url + "/municipalities")["data"]) # (mun, district) -> (nuts3, nuts2, nuts1) TODO: Get from DB
    med_specialties = request_data(root_url + "/med-specialties") # med_spec -> (major, group) TODO: Get from DB
    
    count = 0
    
    while True:
        
        print(f"Fetching from {count + 1} to {count + limit}")
        disps = request_data(root_url + "/dispensations/full", json={"offset": count, "limit": limit})
        
        for pair in disps:
            user_id = pair["user_id"]
            disps_info = pair["dispensations"]
            
            if len(disps_info) == 1:
                continue
            
            total_occurrences[user_id] = []
            multi_class_occurrences[user_id] = []
            
            drug_max_week = {}
            mod_disps_info = []
            
            for disp in disps_info:
                
                # TODO: Get demographic values from queries
                presc_id, disp_id, year, week, drug_box, drug, quantity, \
                    med_spec, municipality, district, gender, age_group = eval(disp)
                    
                # Potential TODO: Maybe add info related to DDD and costs for additional metrics?
                    
                week = year_and_week_to_week(year, week)
                
                # Approximation of last week of consumption of the dispensed boxes
                delta_week = int(epe[drug_box]["period"]) * quantity
                max_week = week + delta_week - 1
                
                if drug in drug_max_week and week <= drug_max_week[drug]:
                    week = drug_max_week[drug] + 1
                    max_week = drug_max_week[drug] + delta_week
                
                drug_max_week[drug] = max_week
                
                mod_disps_info.append([drug, week, max_week,
                                       gender, age_group, municipality, district,
                                       presc_id, disp_id, med_spec])
                
            overall_max_week = max(drug_max_week.values())

            total_overlaps = {} # Drug -> [exp_period, presc_ids, disp_ids]
            same_class_overlaps = {} # Drug class -> Drug -> [exp_period, presc_ids, disp_ids]
            multi_class_overlaps = {} # Drug class -> [exp_period, presc_ids, disp_ids]

            for week in range(1, overall_max_week + 1):
                
                week_disps = {}
                week_disps_by_class = {}
                week_drugs_by_class = {}
                
                first_info = None
                
                for x in mod_disps_info:
                    if not (x[1] <= week <= x[2]):
                        continue
                    
                    if first_info is None:
                        first_info = [user_id] + x[3:7]
                    
                    drug, disp = x[0], x[7:]
                    
                    if drug in week_disps:
                        print("Should not happen!!!")
                    
                    if drug not in week_disps:
                        week_disps[drug] = []
                    week_disps[drug].append(disp)
                    
                    drug_class = drugs[drug][0]
                    if drug_class not in week_drugs_by_class:
                        week_drugs_by_class[drug_class] = []
                        week_disps_by_class[drug_class] = []
                    week_drugs_by_class[drug_class].append(drug)
                    week_disps_by_class[drug_class].append(disp)
                
                week_drugs = frozenset(week_disps.keys())
                week_drug_classes = frozenset(week_drugs_by_class.keys())
                
                total_overlaps = add_overlaps(total_occurrences[user_id], week_drugs, total_overlaps,
                                              week_disps, first_info, min_week_overlap, municipalities, med_specialties)
                
                multi_class_overlaps = add_overlaps(multi_class_occurrences[user_id], week_drug_classes, multi_class_overlaps, 
                                                    week_disps_by_class, first_info, min_week_overlap, municipalities, med_specialties)
                
                for week_drug_class, week_drugs in week_drugs_by_class.items():
                    if week_drug_class not in same_class_overlaps:
                        same_class_overlaps[week_drug_class] = {}
                        same_class_occurrences[week_drug_class] = {}
                        same_class_occurrences[week_drug_class][user_id] = []
                    same_class_overlaps[week_drug_class] = add_overlaps(same_class_occurrences[week_drug_class][user_id],
                                                                        frozenset(week_drugs), same_class_overlaps[week_drug_class],
                                                                        week_disps, first_info, min_week_overlap,
                                                                        municipalities, med_specialties)
                    
            add_if_polypharmacy(total_occurrences[user_id], total_overlaps, min_week_overlap, municipalities, med_specialties)     
            add_if_polypharmacy(multi_class_occurrences[user_id], total_overlaps, min_week_overlap, municipalities, med_specialties)     
            
            # The remaining combinations are no longer active
            # Keep those related to polypharmacy 
            for drug_class, overlaps in same_class_overlaps.items():
                if week_drug_class not in same_class_overlaps:
                    same_class_overlaps[week_drug_class] = {}
                    same_class_occurrences[week_drug_class] = {}
                    same_class_occurrences[week_drug_class][user_id] = []
                add_if_polypharmacy(same_class_occurrences[drug_class][user_id],
                                    overlaps, min_week_overlap, municipalities, med_specialties)

        if len(disps) < limit:
            break
        count += limit
        
    print("Fetched")
    request_data(root_url + "/time-polypharmacy/total/add", json={"data": total_occurrences})
    request_data(root_url + "/time-polypharmacy/same-class/add", json={"data": same_class_occurrences})
    request_data(root_url + "/time-polypharmacy/multi-class/add", json={"data": multi_class_occurrences})
                
if __name__ == "__main__":
    get_polypharmacy_info()