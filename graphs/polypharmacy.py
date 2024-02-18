import numpy as np
import operator
from functools import reduce
from utils import request_data

root_url = "http://localhost:8000/bpsi"
limit = 10**5

def year_and_week_to_week(year, week):
    return (year - 2020) * 53 + week

def week_to_year_and_week(week):
    return 2020 + (week - 1) // 53, (week - 1) % 53 + 1

def get_estimated_periods_of_exposure(quantile=0.75):
    
    # Drug -> Person -> [diffs[], current week]
    diffs = {}

    count = 0
    while True:
        print(f"Fetching from {count + 1} to {count + limit}")
        disps = request_data(root_url + "/dispensations", json={"offset": count, "limit": limit})
        for pair in disps:
            person = pair["user_id"]
            disps_info = pair["dispensations"]
            
            for disp in disps_info:
                year, week, drug, _, quantity = eval(disp)
                week = year_and_week_to_week(year, week)
                
                if drug not in diffs:
                    diffs[drug] = {}
                    
                if person not in diffs[drug]:
                    diffs[drug][person] = [[], week, quantity]
                elif diffs[drug][person][1] == week:
                    diffs[drug][person][2] += quantity
                else:
                    diffs[drug][person][0].append((week - diffs[drug][person][1]) / diffs[drug][person][2])
                    diffs[drug][person][1] = week
                    diffs[drug][person][2] = quantity

        if len(disps) < limit:
            break
        count += limit

    for drug in diffs:
        if len(diffs[drug]) == 1:
            diffs[drug] = list(diffs[drug].values())[0][0][0]
        else:
            lst = list(reduce(operator.add, [x[0] for x in diffs[drug].values()]))
            if len(lst) > 0:
                diffs[drug] = np.quantile(lst, quantile)
            else:
                diffs[drug] = 0
            
    # Save this in the database to avoid repeated calculations
    return diffs

def add_drug_overlap(occurence, week, drug):
    occurence[0] = week
    occurence[1].append(drug)

def add_if_polypharmacy(person, cur_occurence, all_occurences):
    
    # Check if there was polypharmacy and, in that case, if this occurence is not part of the last one
    if cur_occurence[0] == -1 or person in all_occurences and all_occurences[person][-1][0] == cur_occurence[0]:
        return
        
    if person not in all_occurences:
        all_occurences[person] = [cur_occurence]
    else:
        all_occurences[person].append(cur_occurence)

def get_polypharmacy_info(disps, min_week_overlap=8):
    
    diffs = {} # TODO: Call database for known overlaps
    if diffs == {}:
        diffs = get_estimated_periods_of_exposure(disps)
        
    occurences_total = {} # Person -> Occurences
    occurences_same_class = {} # Class -> Person -> Occurences
    
    count = 0
    while True:
        print(f"Fetching from {count + 1} to {count + limit}")
        disps = request_data(root_url + "/dispensations", json={"offset": count, "limit": limit})
        for pair in disps:
            person = pair["user_id"]
            disps_info = pair["dispensations"]
            
            for i, i_disp in enumerate(disps_info):
                i_year, i_week, i_drug, i_class, quantity = eval(i_disp)        
                i_week = year_and_week_to_week(i_year, i_week)
                occurence_total = [-1, [i_drug]]
                occurence_same_class = [-1, [i_drug]]

                for j_disp in disps_info[i+1:]:
                    j_year, j_week, j_drug, j_class, _ = eval(j_disp)
                    j_week = year_and_week_to_week(j_year, j_week)
                    
                    # Assuming each person has their data contiguously saved and ordered chronologically
                    if j_week - i_week > diffs[i_drug] * quantity + min_week_overlap:
                        break
                    
                    if i_drug != j_drug:
                        add_drug_overlap(occurence_total, j_week, j_drug)
                        
                        if i_class == j_class:
                            add_drug_overlap(occurence_same_class, j_week, j_drug)
            
            add_if_polypharmacy(person, occurence_total, occurences_total)
            add_if_polypharmacy(person, occurence_same_class, occurences_same_class[i_class])
            
        if len(disps) < limit:
            break
        count += limit
                
        
if __name__ == "__main__":
    print(get_estimated_periods_of_exposure())