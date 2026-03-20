import numpy as np
import operator
from functools import reduce
from utils import request_data
import matplotlib.pyplot as plt
from mappings import drug_map_en

root_url = "http://localhost:8000/bpsi"
limit = 10**5

def year_and_week_to_week(year, week):
    return (year - 2020) * 53 + week

def week_to_year_and_week(week):
    return 2020 + (week - 1) // 53, (week - 1) % 53 + 1

def calculate_estimated_period_of_exposure(drug_epe, drug, quantile):
    print("Calculating EPE for drug", drug)
    result = np.array(reduce(operator.add, [x[0] for x in drug_epe.values()]), ndmin=1)
    plt.hist(result, np.arange(0, max(result) + 1, 1))
    plt.title(f"Time between dispensations per package ({drug_map_en[drug] if drug in drug_map_en else drug})")
    plt.xlabel("Number of weeks")
    plt.ylabel("Number of occurrences")
    plt.axvline(round(np.quantile(result, quantile)), linestyle="--", color="orange")
    plt.savefig("../drug_dists/" + drug + "_parsed", bbox_inches="tight")
    plt.clf()

def get_drug_distributions(quantile):
        
    # Drug -> User -> [epe[], current week, last quantity]
    epe = {}
    count = 1
    
    while True:
        
        print(f"Fetching from {count} to {count + limit -1}")
        disps = request_data(root_url + "/dispensations/basic", json={"offset": count, "limit": limit})

        for pair in disps:
            user_id = pair["user_id"]
            disps_info = pair["dispensations"]
            
            for disp in disps_info:
                year, week, drug, quantity = eval(disp)
                
                if drug not in ["Cloxazolam", "Clozapina"]:
                    continue
                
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
    for drug in epe:
        calculate_estimated_period_of_exposure(epe[drug], drug, quantile)
        
if __name__ == "__main__":
    get_drug_distributions(0.75)