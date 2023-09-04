
import requests
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import MaxNLocator
from copy import deepcopy

prescriptions_url = "http://localhost:8000/bpsi/prescriptions"
users_url = "http://localhost:8000/bpsi/users"
users_general_url = "http://localhost:8000/bpsi/users/overall"

column_to_title = {
    "gender": "Gender",
    "age_group": "Age Group",
    "prescription_count": "Prescriptions",
    "sum_regular_price": "Regular Price (€)",
    "sum_copayment": "State Copayment (€)",
    "nuts2": "NUTS II",
    "district": "District",
    "drug_type": "Drug Type",
    "drug_name": "Drug",
    "year": "Year",
    "user_count": "Users"
}

def million_formatter(x, pos):
    return f"{x/1000000:.1f}M"

def request_data(url, json=None):
    r = requests.get(url, json=json)
    if r.status_code != 200:
        raise Exception(f"Error {r.status_code}: {r.text}")
    return r.json()
    
# TODO: Maybe try to collapse the two following functions into one...
    
def get_prescription_data(variables, metrics, filters=None):
    if not isinstance(variables, list):
        variables = [variables]
    if not isinstance(metrics, list):
        metrics = [metrics]
        
    json = {"variables": variables, "metrics": metrics}
    if filters:
        filters_copy = deepcopy(filters)
        for filter in filters_copy:
            if not type(filters_copy[filter]) in [list, tuple]:
                filters_copy[filter] = [filters_copy[filter]]
        json["filters"] = filters_copy
    
    return request_data(prescriptions_url, json=json)

def get_users_data(by_drug_type=False, filters=None):

    json = {}
    if filters:
        filters_copy = deepcopy(filters)
        for filter in filters_copy:
            if not type(filters_copy[filter]) in [list, tuple]:
                filters_copy[filter] = [filters_copy[filter]]
        json["filters"] = filters_copy
    
    return request_data(users_url if by_drug_type else users_general_url, json=json)

def get_two_variable_pie_prescription_dataframe(variables, metric, inner_variable):
    data = get_prescription_data(variables, metric)
    
    # Important: The order of the variables is relevant!
    df = pd.DataFrame.from_records(data, index=variables).groupby(variables).sum()
    return df, df.groupby(inner_variable).sum()

def get_prescription_dataframe(variables, metric, ascending=None, x_axis=None, filters=None):
    
    if metric == "user_count":
        data = get_users_data(by_drug_type="drug_type" in variables, filters=filters)
    else:
        data = get_prescription_data([x_axis] + variables if x_axis else variables, metric, filters=filters)
    
    # Convert to dataframe while changing x_axis to index
    if x_axis:
        new_data = []
        for entry in deepcopy(data):
            label = entry[x_axis]
            entry[label] = entry[metric]
            del entry[metric]
            new_data.append(entry)
            del entry[x_axis]
    else:
        new_data = data
        
    # Collapse duplicate rows
    df = pd.DataFrame.from_records(new_data, index=variables).groupby(variables).sum()
    
    # This will eventually be deprecated (the strings have been replaced in the backend)
    if "age_group" in variables:
        df = df.rename(index={"[+80]": "[80+]"})
    
    # Impose a row order
    if ascending is None:
        df = df.sort_index()
    else:
        sum = df.sum(1)
        sum.sort_values(ascending=ascending, inplace=True)
        print(sum)
        df = df.reindex(sum.index)
        
    return df

def plot_two_layer_pie_chart(outer_df, inner_df, metric, plot_colours, title):
    # Plotting the nested pie chart
    fig, ax = plt.subplots()
    
    # Calculating sizes and labels for the inner and outer pie charts
    outer_sizes = []
    outer_labels = []
    inner_sizes = inner_df[metric].tolist()
    inner_labels = inner_df.index.tolist()

    for gender in inner_labels:
        outer_sizes.extend(outer_df.loc[gender][metric].tolist())
        outer_labels.extend(outer_df.loc[gender].index.tolist())
        
    if "[+80]" in outer_labels:
        outer_labels.remove("[+80]")
        outer_labels.append("80+")
        
    #patches, labels, pct_texts = ax.pie(outer_sizes, radius=1, pctdistance=0.75, rotatelabels=True, labels=outer_labels, autopct='%1.1f%%', colors=[plot_colours[label] for label, _ in outer_df.index], wedgeprops=dict(width=0.5, edgecolor='w'))
    #for label, pct_text in zip(labels, pct_texts):
    #    pct_text.set_rotation(label.get_rotation())
    _, labels = ax.pie(outer_sizes, radius=1, labeldistance=0.75, rotatelabels=True, labels=outer_labels, colors=[plot_colours[label] for label, _ in outer_df.index], wedgeprops=dict(width=0.5, edgecolor='w'))
    for label in labels:
        label.set_horizontalalignment("center")
        label.set_verticalalignment("center")
        
    #patches, labels, pct_texts = ax.pie(inner_sizes, radius=0.5, labeldistance=0.25, pctdistance=0.55, labels=inner_labels, autopct='%1.1f%%', colors=[plot_colours[label] for label in inner_labels], wedgeprops=dict(width=0.5, edgecolor='w'))
    _, labels = ax.pie(inner_sizes, radius=0.5, labeldistance=0.5, labels=inner_labels, colors=[plot_colours[label] for label in inner_labels], wedgeprops=dict(width=0.5, edgecolor='w'))
    for label in labels:
        label.set_horizontalalignment("center")
        label.set_verticalalignment("center")
    
    # Equal aspect ratio ensures that pie is drawn as a circle
    ax.axis('equal')  
    plt.title(title)
    plt.show()

def plot_graph(df, title, kind, x_axis_label="", y_axis_label="",
               plot_colours=None, stacked=False, style=None, y_formatter=None):
    if plot_colours:
        labels = df.columns.tolist()
        plot_colours = [plot_colours[label] if label in plot_colours else "#2E88B6" for label in labels]
    
    axes = df.plot(kind=kind, title=title, rot=0, style=style, stacked=stacked, color=plot_colours)
    axes.get_xaxis().set_label_text(x_axis_label)
    axes.get_xaxis().set_major_locator(MaxNLocator(integer=True))
    
    if y_formatter:
        axes.get_yaxis().set_major_formatter(y_formatter)
    axes.get_yaxis().set_label_text(y_axis_label)
    
    plt.draw()
    plt.show()