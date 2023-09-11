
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
    "nuts1": "NUTS I",
    "nuts2": "NUTS II",
    "district": "District",
    "drug_type": "Drug Type",
    "drug_name": "Drug",
    "year": "Year",
    "user_count": "Users"
}

def convert_to_iterable(value):
    if type(value) in [list, tuple]:
        return value
    return [value]

def million_formatter(x, pos):
    return f"{x/1000000:.1f}M"

def request_data(url, json=None):
    r = requests.get(url, json=json)
    json = r.json()
    if r.status_code != 200:
        raise Exception(f"Error {r.status_code}: {json['error']}")
    return json

def get_data(variables, metrics, filters=None):
    variables = convert_to_iterable(variables)
    metrics = convert_to_iterable(metrics)
        
    json = {"variables": variables, "metrics": metrics}
    if metrics == ["user_count"]:
        if "drug_type" in variables:
            url = users_url
        else:
            url = users_general_url
    else:
        url = prescriptions_url
        
    if filters:
        filters_copy = deepcopy(filters)
        for filter in filters_copy:
            filters_copy[filter] = convert_to_iterable(filters_copy[filter])
        json["filters"] = filters_copy

    return request_data(url, json=json)

def get_prescription_dataframe(variable, metric, ascending=None, divide_by=None, filters=None):
    data = get_data([divide_by, variable] if divide_by else variable,
                    metric, filters=filters)
    
    # Convert to dataframe while changing divide_by to index
    if divide_by:
        new_data = []
        for entry in deepcopy(data):
            label = entry[divide_by]
            entry[label] = entry[metric]
            del entry[metric]
            new_data.append(entry)
            del entry[divide_by]
    else:
        new_data = data
        
    print(new_data)
    # Collapse duplicate rows
    df = pd.DataFrame.from_records(new_data, index=variable).groupby(variable).sum()
    
    # This will eventually be deprecated (the strings have been replaced in the backend)
    #if variable == "age_group":
    #    df = df.rename(index={"[+80]": "[80+]"})
    
    # Impose a row order
    if ascending is None:
        df = df.sort_index()
    else:
        sum = df.sum(1)
        sum.sort_values(ascending=ascending, inplace=True)
        print(sum)
        df = df.reindex(sum.index)
        
    return df

def plot_graph(df, title, kind="bar", x_axis_label="", y_axis_label="",
               plot_colours=None, stacked=False, style=None, 
               x_formatter=None, y_formatter=None,
               rel_freq=False, total=False):
    
    if plot_colours:
        labels = df.columns.tolist()
        plot_colours = [plot_colours[label] if label in plot_colours else "#2E88B6" for label in labels]
    
    if kind == "bar" and len(df.index) > 5:
        kind = "barh"
        x_axis_label, y_axis_label = y_axis_label, x_axis_label
        x_formatter, y_formatter = y_formatter, x_formatter
        
    axes = df.plot(kind=kind, title=title, rot=0, style=style, stacked=stacked, color=plot_colours)
    axes.legend(bbox_to_anchor=(1, 0.5), loc='center left', frameon=False)
    axes.get_xaxis().set_label_text(x_axis_label)
    axes.get_yaxis().set_label_text(y_axis_label)
    axes.get_xaxis().set_major_locator(MaxNLocator(integer=True))
    
    if x_formatter:
        axes.get_xaxis().set_major_formatter(x_formatter)
    if y_formatter:
        axes.get_yaxis().set_major_formatter(y_formatter)
    
    df_total = df.sum(axis=1)
    
    if rel_freq:
        
        df_rel = df.div(df_total, axis=0) * 100
    
        # iterate through the containers
        for c in axes.containers:

            # get the current segment label (a string); corresponds to column / legend
            label = c.get_label()
            
            # create custom labels with percent
            labels = df_rel[label].round(2).astype(str) + '%'
            
            # add the annotation
            axes.bar_label(c, labels=labels, label_type='center', 
                           rotation=-90 if kind == "barh" else 0, 
                           fontsize=9)
    
    if total:
        # annotate the top of the bar with the full count
        axes.bar_label(axes.containers[-1], label_type='edge', 
                       rotation=0, fontsize=9)
    
    plt.tight_layout()
    plt.draw()
    plt.show()
    
    
##################################################################################################
    
def get_two_variable_pie_prescription_dataframe(variables, metric, inner_variable):
    data = get_data(variables, metric)
    
    # Important: The order of the variables is relevant!
    df = pd.DataFrame.from_records(data, index=variables).groupby(variables).sum()
    return df, df.groupby(inner_variable).sum()    
    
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