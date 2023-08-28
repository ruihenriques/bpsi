import pandas as pd
import requests
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from copy import deepcopy

url = "http://localhost:8000/bpsi/prescriptions"

def million_formatter(x, pos):
    return f"{x/1000000:.0f}M"

def get_prescription_data(variables, metrics, filters=None):
    if not isinstance(variables, list):
        variables = [variables]
    if not isinstance(metrics, list):
        metrics = [metrics]
    json = {"variables": variables, "metrics": metrics}
    if filters:
        json["filters"] = filters
    data = requests.get(url, json=json)
    return data.json()

def get_prescription_dataframe(variables, metric, x_axis):
    assert x_axis in variables
    data = get_prescription_data(variables, metric)
    
    # Convert to dataframe while changing x_axis to index
    variables.pop(variables.index(x_axis))
    new_data = []
    for entry in deepcopy(data):
        label = entry[x_axis]
        entry[label] = entry[metric]
        del entry[metric]
        new_data.append(entry)
        del entry[x_axis]
        
    # Collapse duplicate rows
    return pd.DataFrame.from_records(new_data, index=variables).groupby(variables).sum() 

def plot_line_graph(df, title, kind, style=None, y_formatter=None):
    print(df)
    if kind == "pie":
        pass # TODO
    axes = df.plot(kind=kind, title=title, rot=0, style=style)
    axes.get_xaxis().set_label_text("")
    axes.get_xaxis().set_major_locator(MaxNLocator(integer=True))
    if y_formatter:
        axes.get_yaxis().set_major_formatter(y_formatter)
    plt.draw()
    plt.show()
    
if __name__ == "__main__":
    df = get_prescription_dataframe(["drug_type", "year"], "prescription_count", "drug_type")
    plot_line_graph(df, "Prescriptions by Drug Type", "line", y_formatter=million_formatter)