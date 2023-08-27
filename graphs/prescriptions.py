import pandas as pd
import requests
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from copy import deepcopy

url = "http://localhost:8000/bpsi/prescriptions"

def million_formatter(x, pos):
    return f"{x/1000000:.0f}M"

def get_prescription_data(variables, metrics):
    data = requests.get(url, json={"variables": variables, "metrics": metrics})
    return data.json()

def get_prescription_dataframes(variables, metrics, x_axis):
    data = get_prescription_data(variables, metrics)
    variables.pop(variables.index(x_axis))
    dataframes = {}
    for metric in metrics:
        new_data = []
        for entry in deepcopy(data):
            print(entry)
            label = entry[x_axis]
            entry[label] = entry[metric]
            for metric_alt in metrics:
                del entry[metric_alt]
            new_data.append(entry)
            del entry[x_axis]
        dataframes[metric] = pd.DataFrame.from_records(new_data, index=variables)
        dataframes[metric] = dataframes[metric].groupby(variables).sum()
    return dataframes

def get_prescription_graphs(variables, metrics, titles, x_axis):
    df = get_prescription_dataframes(variables, metrics, x_axis)
    for title, metric in zip(titles, metrics):
        print(metric)
        axes = df[metric].plot(kind="line", title=title, rot=0)
        axes.get_xaxis().set_label_text("")
        axes.get_xaxis().set_major_locator(MaxNLocator(integer=True))
        axes.get_yaxis().set_major_formatter(million_formatter)
        plt.draw()
    plt.show()
    

if __name__ == "__main__":
    get_prescription_graphs(["drug_type", "year"], 
                            ["prescription_count", "sum_prescribed_qty", "sum_dispensed_qty"], 
                            ["Number of prescriptions by drug type and year",
                             "Sum of prescribed units by drug type and year",
                             "Sum of dispensed units by drug type and year"], "drug_type")