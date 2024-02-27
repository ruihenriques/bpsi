import numpy as np
import operator
from functools import reduce
from utils import request_data
from multiprocessing import Pool

root_url = "http://localhost:8000/bpsi"
limit = 5 * 10**5

def year_and_week_to_week(year, week):
    return (year - 2020) * 53 + week

def week_to_year_and_week(week):
    return 2020 + (week - 1) // 53, (week - 1) % 53 + 1

def calculate_estimated_period_of_exposure(args):
    
    drug_epe, drug, quantile = args
    
    if len(drug_epe) == 1:
        result = list(drug_epe.values())[0][0][0]
    else:
        result = list(reduce(operator.add, [x[0] for x in drug_epe.values()]))
        if len(result) > 0:
            result = np.quantile(result, quantile)
        else:
            result = 0
            
    return drug, quantile, result

def add_estimated_periods_of_exposure(quantile):
        
    # Drug -> User -> [epe[], current week]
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
                    epe[drug][user_id][0].append((week - epe[drug][user_id][1]) / epe[drug][user_id][2])
                    epe[drug][user_id][1] = week
                    epe[drug][user_id][2] = quantity
            
        if len(disps) < limit:
            break
        
        count += limit
        
    print("Fetched")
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

def add_drug_overlap(occurence, week, event):
    print("HELLO")
    occurence[0] = week
    occurence[1].append(event)

def add_if_polypharmacy(user_id, cur_occurence, all_occurences):
    
    if cur_occurence[0] != -1:
        print("EEEEE", cur_occurence[0])
    
    # Check if there was polypharmacy and, in that case, if this occurence is not part of the last one
    if cur_occurence[0] == -1 or user_id in all_occurences and all_occurences[user_id][-1][0] == cur_occurence[0]:
        return
        
    if user_id not in all_occurences:
        all_occurences[user_id] = [cur_occurence[1:]]
    else:
        all_occurences[user_id].append(cur_occurence[1:])

def get_polypharmacy_info(quantile=0.75, min_week_overlap=8):
    
    epe = get_estimated_periods_of_exposure(quantile)
    if epe == {}:
        add_estimated_periods_of_exposure(quantile=quantile)
        epe = get_estimated_periods_of_exposure(quantile)   
        
    occurences_total = {} # User -> Occurences
    occurences_same_class = {} # Class -> User -> Occurences
    occurences_class_count = {} # Class -> User -> Occurences (classes only)
    
    count = 0
    
    while True:
        
        print(f"Fetching from {count + 1} to {count + limit}")
        disps = request_data(root_url + "/dispensations/full", json={"offset": count, "limit": limit})
        
        for pair in disps:
            user_id = pair["user_id"]
            disps_info = pair["dispensations"]
            
            if len(disps_info) == 1:
                continue
            
            for i, i_disp in enumerate(disps_info):
                
                i_presc_id, i_disp_id, i_year, i_week, i_drug, i_class, i_subclass, i_quantity, \
                    i_med_spec, i_spec_group, i_spec_major, \
                    i_mun, i_district, i_nuts3, i_nuts2, i_nuts1, \
                    i_gender, i_age_group = eval(i_disp)
                    
                # TODO: Do something with subclasses (though we don't have a value for all of them...)
                # Potential TODO: Maybe add info related to DDD and costs for additional metrics?
                    
                i_week = year_and_week_to_week(i_year, i_week)
                
                # Using the first dispensation's data for the statistic data 
                occurence_total = [-1, [(i_drug, i_presc_id, i_disp_id, 
                                   i_med_spec, i_spec_group, i_spec_major)],
                                   i_mun, i_district, i_nuts3, i_nuts2, i_nuts1, 
                                   i_age_group, i_gender]
                
                occurence_same_class = [-1, [(i_drug, i_presc_id, i_disp_id, 
                                        i_med_spec, i_spec_group, i_spec_major)],
                                        i_mun, i_district, i_nuts3, i_nuts2, i_nuts1, 
                                        i_age_group, i_gender]
                
                occurence_class_count = [-1, [(i_class, i_presc_id, i_disp_id, 
                                         i_med_spec, i_spec_group, i_spec_major)],
                                         i_mun, i_district, i_nuts3, i_nuts2, i_nuts1, 
                                         i_age_group, i_gender]
                
                # Approximation of last week of consumption of the dispensed boxes
                # TODO: Maybe repeat the process in the EPE calculation and aggregate
                # dispensations in the same week of the same drug?
                i_max_week = i_week + epe[i_drug]["period"] * i_quantity

                for j_disp in disps_info[i+1:]:
                    
                    j_presc_id, j_disp_id, j_year, j_week, j_drug, j_class, j_subclass, j_quantity, \
                        j_med_spec, j_spec_group, j_spec_major, _, _, _, _, _, _, _ = eval(j_disp)
                    j_week = year_and_week_to_week(j_year, j_week)
                    
                    # Assuming each user_id has their data contiguously saved and ordered chronologically
                    
                    if i_max_week - j_week < min_week_overlap:
                        break # The gap will never be enough for polypharmacy
                    
                    j_max_week = j_week + epe[j_drug]["period"] * j_quantity
                    max_week = min(i_max_week, j_max_week)
                    
                    if max_week - j_week < min_week_overlap:
                        continue
                    
                    if i_drug != j_drug:
                        print("BEFORE OVERLAP", occurence_total)
                        add_drug_overlap(occurence_total, j_week, (j_drug, j_presc_id, j_disp_id, j_med_spec, j_spec_group, j_spec_major))
                        print("AFTER OVERLAP", occurence_total)
                        
                        if i_class == j_class:
                            add_drug_overlap(occurence_same_class, j_week, (j_drug, j_presc_id, j_disp_id, j_med_spec, j_spec_group, j_spec_major))
                        else:
                            add_drug_overlap(occurence_class_count, j_week, (j_class, j_presc_id, j_disp_id, j_med_spec, j_spec_group, j_spec_major))
            
                add_if_polypharmacy(user_id, occurence_total, occurences_total)
                add_if_polypharmacy(user_id, occurence_class_count, occurences_class_count)
                if i_class not in occurences_same_class:
                    occurences_same_class[i_class] = {}
                add_if_polypharmacy(user_id, occurence_same_class, occurences_same_class[i_class])
        
        break 
        #if len(disps) < limit:
            #break
        #count += limit
        
    print("Fetched")
    print(occurences_total)
    print(occurences_same_class)
    print(occurences_class_count)
    request_data(root_url + "/time-polypharmacy/total/add", json={"data": occurences_total})
    request_data(root_url + "/time-polypharmacy/same-class/add", json={"data": occurences_same_class})
    request_data(root_url + "/time-polypharmacy/multi-class/add", json={"data": occurences_class_count})
                
if __name__ == "__main__":
    get_polypharmacy_info()