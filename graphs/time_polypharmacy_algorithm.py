import numpy as np
import operator
from functools import reduce
from utils import request_data
from multiprocessing import Pool

root_url = "http://localhost:8000/bpsi"
limit = 10**5

def year_and_week_to_week(year, week):
    return (year - 2020) * 53 + week

def week_to_year_and_week(week):
    return 2020 + (week - 1) // 53, (week - 1) % 53 + 1

def calculate_estimated_period_of_exposure(drug_epe, drug, quantile):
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
    count = 1
    
    while True:
        
        print(f"Fetching from {count} to {count + limit - 1}")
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
        periods = pool.starmap(calculate_estimated_period_of_exposure, [(epe[drug], drug, quantile) for drug in epe])
    
    request_data(root_url + "/epe/add", json={"periods": periods})

def get_estimated_periods_of_exposure(quantile):
    periods = request_data(root_url + "/epe/get", json={"quantile": quantile})
    result = {}
    
    for period in periods:
        drug = period.pop("drug")
        result[drug] = period
    
    return result
        
#########################################################################################################################
        
def add_if_polypharmacy(occurences, overlaps, min_week_overlap, drug_class=None):
    for overlap in overlaps.values():
        if overlap[0] >= min_week_overlap:
            if drug_class is None:
                occurences.append(overlap[1:-1] + [list(overlap[-1])])
            else:
                occurences.append([drug_class] + overlap[1:-1] + [list(overlap[-1])])

def add_overlaps(occurences, drug_set, overlaps, week_disps, first_info, min_week_overlap, delta_week, drug_class=None):
    
    new_overlaps = {}
        
    for overlap_drug_set in list(overlaps.keys()):

        # All combinations must have their exposure period updated
        # no matter if still active or not
        overlaps[overlap_drug_set][0] += delta_week
        if not overlap_drug_set.issubset(drug_set):
            continue
        
        # Extract the active combinations
        # and add them a week in the overlap period
        # as well as any new information
        new_overlaps[overlap_drug_set] = overlaps[overlap_drug_set]
        del overlaps[overlap_drug_set]
        
        new_overlaps[overlap_drug_set][0] += 1
        
        # Only add dispensations related to the drugs in the subset
        for drug in overlap_drug_set:
            for disp in week_disps[drug]:
                new_overlaps[overlap_drug_set][-1].add(disp)
    
    # There is only an overlap if more than a drug is being consumed at the same time
    # Otherwise there is no need to look for them                
    if len(drug_set) >= 2 and drug_set not in new_overlaps:
        
        # Add new overlap if it does not exist yet
        # week_count, user_id, gender, age_group, municipality, district, [disp_id]
        new_overlaps[drug_set] = [1, *first_info, set()]
        
        for week_disps_by_drug in week_disps.values():
            for disp in week_disps_by_drug:
                new_overlaps[drug_set][-1].add(disp)
                
    # Process overlaps that have been interrupted
    add_if_polypharmacy(occurences, overlaps, min_week_overlap, drug_class=drug_class)
    return new_overlaps
    
def get_polypharmacy_info(quantile=0.75, min_week_overlap=8, num_procs=None):
    
    epe = get_estimated_periods_of_exposure(quantile)
    
    if epe == {}:
        print(f"No EPE on database for quantile {quantile}, calculating...")
        add_estimated_periods_of_exposure(quantile=quantile)
        epe = get_estimated_periods_of_exposure(quantile)   
    
    drugs = request_data(root_url + "/drugs") # drug -> (class, subclass)
    
    count = 1
    
    pool = Pool(num_procs) # Set num_procs for 
    
    while True:
        
        print(f"Fetching from {count} to {count + limit - 1}")
        disps = request_data(root_url + "/dispensations/full", json={"offset": count, "limit": limit})
        
        total_occurrences = [] # [user_id, disp_info, [disp_id]]
        same_class_occurrences = [] # [user_id, drug_class, disp_info, [disp_id]]
        multi_class_occurrences = [] # [user_id, disp_info, [disp_id]]
        
        for pair in disps:
            
            disps_info = pair["dispensations"]
            
            if len(disps_info) == 1:
                continue # No chance for polypharmacy
            
            overall_min_week = None
            drug_max_week = {}
            mod_disps_info = []
            relevant_weeks = set()
                        
            for disp in disps_info:
                
                disp_id, year, week, drug, quantity, municipality, district, age_group, gender = eval(disp)
                
                if drug == "Pregabalina":
                    continue # Ignore for our analysis
                    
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
                
                relevant_weeks.add(week)
                relevant_weeks.add(max_week + 1)

            total_overlaps = {} # Drugs -> [exp_period, [disp_id]]
            same_class_overlaps = {} # Drug class -> Drugs -> [exp_period, [disp_id]]
            multi_class_overlaps = {} # Drug classes -> [exp_period, [disp_id]]

            relevant_weeks = sorted(list(relevant_weeks))
            for i in range(len(relevant_weeks)):
                
                delta_week = 0 if i == 0 else relevant_weeks[i] - relevant_weeks[i-1] - 1
                
                week_disps = {} # Drug -> [disp_id]
                week_disps_by_class = {} # Class -> [disp_id]
                week_drugs_by_class = {} # Class -> [drug]
                
                first_info = None

                for x in mod_disps_info:
                    
                    if not (x[1] <= relevant_weeks[i] <= x[2]):
                        continue
                    
                    if first_info is None:
                        year, _ = week_to_year_and_week(relevant_weeks[i])
                        first_info = [year] + x[3:7]
                    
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
                       
                total_overlaps_wrapper = pool.apply_async(add_overlaps,
                                            args=(total_occurrences, week_drugs, total_overlaps,
                                                  week_disps, first_info, min_week_overlap, delta_week))
                
                multi_class_overlaps_wrapper = pool.apply_async(add_overlaps,
                                                    args=(multi_class_occurrences, week_drug_classes, multi_class_overlaps, 
                                                          week_disps_by_class, first_info, min_week_overlap, delta_week))
                
                for week_drug_class, week_drugs in week_drugs_by_class.items():
                    if week_drug_class not in same_class_overlaps:
                        same_class_overlaps[week_drug_class] = {}
                    same_class_overlaps_wrapper = pool.apply_async(add_overlaps,
                                                            args=(same_class_occurrences, frozenset(week_drugs),
                                                                  same_class_overlaps[week_drug_class],
                                                                  week_disps, first_info, min_week_overlap,
                                                                  delta_week, week_drug_class))
                    
                    same_class_overlaps[week_drug_class] = same_class_overlaps_wrapper.get()
                    
                total_overlaps = total_overlaps_wrapper.get()
                multi_class_overlaps = multi_class_overlaps_wrapper.get()

        print("Sending polypharmacy events...")
        
        request_info = {"total": total_occurrences,
                        "same-class": same_class_occurrences,
                        "multi-class": multi_class_occurrences}
        
        pool.starmap_async(request_data, [(f"{root_url}/time-polypharmacy/{k}/add", {"data": v})
                                          for k, v in request_info.items()])
        
        if len(disps) < limit:
            break
        
        count += limit
        break
        
    print("Finished!")
    
                
if __name__ == "__main__":
    #add_estimated_periods_of_exposure(0.75)
    get_polypharmacy_info()