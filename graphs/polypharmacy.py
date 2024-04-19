import numpy as np
import operator
from functools import reduce
from utils import request_data
from multiprocessing import Pool
from itertools import chain, combinations

root_url = "http://localhost:8000/bpsi"
limit = 5 * 10**5

#test_data = [{"user_id": 1, "dispensations": [
#    '1, 1, 2020, 1, 477, "Ácido valpróico", 1, 1.5, 1.23, 0.56, "Psiquiatria", "Barreiro", "Setúbal", "M", "60-69"',
#    '2, 2, 2020, 3, 470, "Ácido valpróico", 2, 9, 6.46, 3.14, "Neurologia", "Moita", "Setúbal", "M", "70-79"',
#    '2, 3, 2020, 9, 473, "Ácido valpróico", 2, 9, 7.41, 5.24, "Neurologia", "Moita", "Setúbal", "M", "70-79"',
#    '3, 4, 2020, 14, 263, "Alprazolam", 2, 3, 12.11, 1.41, "Cardiologia", "Setúbal", "Setúbal", "M", "70-79"',
#    '3, 5, 2020, 17, 135, "Alprazolam", 2, 3, 7.11, 5.41, "Cardiologia", "Setúbal", "Setúbal", "M", "70-79"',
#    '3, 6, 2020, 19, 135, "Alprazolam", 2, 3, 2.11, 0.41, "Cardiologia", "Setúbal", "Setúbal", "M", "70-79"',
#    '4, 7, 2020, 23, 121, "Bromazepam", 2, 3, 9.92, 1.26, "Neurologia", "Seixal", "Setúbal", "M", "70-79"',
#]}]

def year_and_week_to_week(year, week):
    return (year - 2020) * 53 + week

def week_to_year_and_week(week):
    return 2020 + (week - 1) // 53, (week - 1) % 53 + 1

def calculate_estimated_period_of_exposure(args):
    drug_epe, drug, quantile = args
    print("Calculating EPE for", drug)
        
    try:
        result = list(reduce(operator.add, [x[0] for x in drug_epe.values()]))
        if len(result) > 0:
            result = round(np.quantile(result, quantile))
        else:
            result = 0
    except:
        result = 0
            
    return drug, quantile, result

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
                year, week, drug, quantity = eval(disp)
                week = year_and_week_to_week(year, week)
                
                if drug not in epe:
                    epe[drug] = {}
                    
                if user_id not in epe[drug]:
                    epe[drug][user_id] = [[], week, quantity]
                elif epe[drug][user_id][1] == week:
                    epe[drug][user_id][2] += quantity
                else:
                    period = (week - epe[drug][user_id][1]) / epe[drug][user_id][2]
                    if period <= 26: # Ignore dispensations with a gap longer than 26 weeks (half a year)
                        epe[drug][user_id][0].append(period)
                    epe[drug][user_id][1] = week
                    epe[drug][user_id][2] = quantity
            
        if len(disps) < limit:
            break
            
        count += limit
        
    print("Finished!")
    with Pool() as pool:
        periods = pool.map(calculate_estimated_period_of_exposure, [(epe[drug], drug, quantile) for drug in epe])
    
    request_data(root_url + "/epe/add", json={"periods": periods})

def get_estimated_periods_of_exposure(quantile):
    periods = request_data(root_url + "/epe/get", json={"quantile": quantile})
    result = {}
    
    for period in periods:
        drug = period.pop("drug")
        result[drug] = period
    
    return result
        
#########################################################################################################################
        
def get_subsets(iterable, min_len=1):
    s = list(iterable)
    return list(frozenset(x) for x in chain.from_iterable(combinations(s, r) for r in range(min_len, len(s)+1)))

def add_if_polypharmacy(occurences, overlaps, min_week_overlap, drug_class=None):
    for overlap in overlaps.values():
        if overlap[0] >= min_week_overlap:
            print(overlap)
            print()
            if drug_class is None:
                occurences.append(overlap[1:-1] + [list(overlap[-1])])
            else:
                occurences.append([drug_class] + overlap[1:-1] + [list(overlap[-1])])

def add_overlaps(occurences, drug_set, overlaps, week_disps, first_info, min_week_overlap, drug_class=None):
    
    new_overlaps = {}
    
    if len(drug_set) > 0:
        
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
            
            # Only add dispensations related to the drugs in the subset
            for drug, week_disps_by_drug in week_disps.items():
                if drug in drug_subset:
                    for disp in week_disps_by_drug:
                        new_overlaps[drug_subset][-1].add(disp)
                        
        # Add new overlap if it does not exist yet
        if drug_set not in new_overlaps:
            
            # week_count, user_id, gender, age_group, municipality, district, [disp_id]
            new_overlaps[drug_set] = [1, *first_info, set()]
            
            for week_disps_by_drug in week_disps.values():
                for disp in week_disps_by_drug:
                    new_overlaps[drug_set][-1].add(disp)
    
    # Process overlaps that have been interrupted
    add_if_polypharmacy(occurences, overlaps, min_week_overlap, drug_class=drug_class)
    return new_overlaps
    
def get_polypharmacy_info(quantile=0.75, min_week_overlap=8):
    
    epe = get_estimated_periods_of_exposure(quantile)
    
    if epe == {}:
        print(f"No EPE on database for quantile {quantile}, calculating...")
        add_estimated_periods_of_exposure(quantile=quantile)
        epe = get_estimated_periods_of_exposure(quantile)   
        
    total_occurrences = [] # [user_id, disp_info, [disp_id]]
    same_class_occurrences = [] # [user_id, drug_class, disp_info, [disp_id]]
    multi_class_occurrences = [] # [user_id, disp_info, [disp_id]]
    
    drugs = request_data(root_url + "/drugs") # drug -> (class, subclass)
    
    count = 0
    
    while True:
        
        print(f"Fetching from {count + 1} to {count + limit}")
        disps = request_data(root_url + "/dispensations/full", json={"offset": count, "limit": limit})
        
        for pair in disps:
            user_id = pair["user_id"]
            disps_info = pair["dispensations"]
            
            if len(disps_info) == 1:
                continue # No chance for polypharmacy
            
            overall_min_week = None
            drug_max_week = {}
            mod_disps_info = []
            
            for disp in disps_info:
                
                disp_id, year, week, drug, quantity, municipality, district, age_group, gender = eval(disp)
                                        
                week = year_and_week_to_week(year, week)
                
                if overall_min_week is None:
                    overall_min_week = week
                
                # Approximation of last week of consumption of the dispensed boxes
                delta_week = epe[drug]["period"] * quantity
                max_week = week + delta_week - 1
                
                if drug in drug_max_week and week <= drug_max_week[drug]:
                    week = drug_max_week[drug] + 1
                    max_week = drug_max_week[drug] + delta_week
                
                drug_max_week[drug] = max_week
                
                mod_disps_info.append([drug, week, max_week,
                                       gender, age_group, municipality, district,
                                       disp_id])
                
            overall_max_week = max(drug_max_week.values())

            total_overlaps = {} # Drugs -> [exp_period, [disp_id]]
            same_class_overlaps = {} # Drug class -> Drugs -> [exp_period, [disp_id]]
            multi_class_overlaps = {} # Drug classes -> [exp_period, [disp_id]]

            for week in range(int(overall_min_week), int(overall_max_week) + 1):
                week_disps = {} # Drug -> [disp_id]
                week_disps_by_class = {} # Class -> [disp_id]
                week_drugs_by_class = {} # Class -> [drug]
                
                first_info = None

                for x in mod_disps_info:
                    
                    if not (x[1] <= week <= x[2]):
                        continue
                    
                    if first_info is None:
                        first_info = [user_id] + x[3:7]
                    
                    drug, disp = x[0], x[7]
                    
                    if drug in week_disps:
                        print("Should not happen!!!")
                    
                    week_disps[drug] = [disp]
                    
                    drug_class = drugs[drug][0]
                    
                    if drug_class not in week_drugs_by_class:
                        week_drugs_by_class[drug_class] = []
                        week_disps_by_class[drug_class] = []      
                    week_drugs_by_class[drug_class].append(drug)
                    week_disps_by_class[drug_class].append(disp)

                week_drugs = frozenset(week_disps.keys())
                week_drug_classes = frozenset(week_drugs_by_class.keys())
                
                total_overlaps = add_overlaps(total_occurrences,
                                              week_drugs, total_overlaps,
                                              week_disps, first_info, min_week_overlap)
                
                multi_class_overlaps = add_overlaps(multi_class_occurrences,
                                                    week_drug_classes, multi_class_overlaps, 
                                                    week_disps_by_class, first_info, min_week_overlap)
                
                for week_drug_class, week_drugs in week_drugs_by_class.items():
                    if week_drug_class not in same_class_overlaps:
                        same_class_overlaps[week_drug_class] = {}
                    same_class_overlaps[week_drug_class] = add_overlaps(same_class_occurrences,
                                                                        frozenset(week_drugs), same_class_overlaps[week_drug_class],
                                                                        week_disps, first_info, min_week_overlap, drug_class=week_drug_class)
                    
            # Process remaining active overlaps
                    
            add_if_polypharmacy(total_occurrences, total_overlaps, min_week_overlap)     
            add_if_polypharmacy(multi_class_occurrences, multi_class_overlaps, min_week_overlap)     
            
            for drug_class, overlaps in same_class_overlaps.items():
                add_if_polypharmacy(same_class_occurrences, overlaps, min_week_overlap, drug_class=drug_class)

        if len(disps) < limit:
            break
        count += limit
        
    print("Finished!")
    request_data(root_url + "/time-polypharmacy/total/add", json={"data": total_occurrences})
    request_data(root_url + "/time-polypharmacy/same-class/add", json={"data": same_class_occurrences})
    request_data(root_url + "/time-polypharmacy/multi-class/add", json={"data": multi_class_occurrences})
                
if __name__ == "__main__":
    #add_estimated_periods_of_exposure(0.75)
    get_polypharmacy_info()