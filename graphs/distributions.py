import numpy as np
import operator
from functools import reduce
from utils import request_data
from multiprocessing import Pool
import matplotlib.pyplot as plt
from scipy.stats import kurtosis

root_url = "http://localhost:8000/bpsi"
limit = 5 * 10**5

def year_and_week_to_week(year, week):
    return (year - 2020) * 53 + week

def calculate_estimated_period_of_exposure(drug_box_epe, drug_box):
    #print("Calculating EPE for drug box", drug_box)
    
    result = np.array(reduce(operator.add, [x[0] for x in drug_box_epe.values()]), ndmin=1)
    if len(result) == 0:
        print(drug_box, "has no EPE values")
        return
    plt.hist(result, np.arange(0, max(result) + 1, 1))
    plt.title(drug_box + " - Kurtosis: " + str(kurtosis(result)))
    #plt.show()
    plt.savefig("../box_dists/" + drug_box, bbox_inches="tight")
    plt.clf()

def get_drug_box_distributions():
        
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
    for drug_box in epe:
        result = np.array(reduce(operator.add, [x[0] for x in epe[drug_box].values()]), ndmin=1)
        if len(result) == 0:
            print(drug_box, "has no EPE values")
            return
        plt.hist(result, np.arange(0, max(result) + 1, 1))
        plt.title(drug_box + " - Kurtosis: " + str(kurtosis(result)))
        plt.savefig("../box_dists/" + drug_box, bbox_inches="tight")
        plt.clf()
        
get_drug_box_distributions()