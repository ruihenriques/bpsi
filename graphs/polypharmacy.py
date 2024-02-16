import numpy as np
from functools import reduce
from utils import request_data

root_url = "http://localhost:8000/bpsi"

disps = request_data(root_url + "/dispensations")
quantile = 0.9

# Drug -> Person -> [diffs[], current week]
diffs = {}

for person, year, week, drug, quantity in disps:
    week = (year - 2020) * 53 + week
    if drug not in diffs:
        diffs[drug] = {}
    if person not in diffs[drug]:
        diffs[drug][person] = [[], week]
    elif diffs[drug][person][1] != week:
        diffs[drug][person][0].append((week - diffs[drug][person][1]) / quantity)
        diffs[drug][person][1] = week
        
for drug in diffs:
    print(diffs[drug].values())
    if len(diffs[drug]) == 1:
        diffs[drug] = list(diffs[drug].values())[0][0][0]
    else:
        diffs[drug] = np.quantile(reduce(lambda x, y: x[0] + y[0], diffs[drug].values()), quantile)
    
print(diffs)