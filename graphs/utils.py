
import requests
import matplotlib.pyplot as plt
import pandas as pd
from copy import deepcopy
from calendar import isleap
from mappings import label_map

prescriptions_url = "http://localhost:8000/bpsi/prescriptions"
users_by_drug_type_url = "http://localhost:8000/bpsi/users/by-drug-type"
users_by_drug_name_url = "http://localhost:8000/bpsi/users/by-drug-name"
polipharmacy_url = "http://localhost:8000/bpsi/polipharmacy"

gender_plot_colours = {"M": "#2E88B6", "F": "#EFA7AC", "-1": "orange"}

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

def get_data(variables, metrics, filters=None, ascending=None):
    
    variables = convert_to_iterable(variables)
    metrics = convert_to_iterable(metrics)
        
    json = {"variables": variables, "metrics": metrics}
    if metrics == ["user_count"]:
        if "drug_name" in variables:
            url = users_by_drug_name_url
        else:
            url = users_by_drug_type_url
    elif metrics == ["count_presc_details"]:
        url = polipharmacy_url
    else:
        url = prescriptions_url
        
    if filters is not None:
        filters_copy = deepcopy(filters)
        for filter in filters_copy:
            filters_copy[filter] = convert_to_iterable(filters_copy[filter])
        json["filters"] = filters_copy
        
    if ascending is not None:
        json["order_by"] = [(metric, ascending) for metric in metrics]

    return request_data(url, json=json)

def get_prescription_dataframe(variable, metric, language="EN", ascending=None, 
                               rel_freq_bars=False, divide_by=None, filters=None, years=None):
    
    if metric in ["sum_prescribed_dids", "sum_dispensed_dids"]:
        new_metric = [metric.replace("dids", "ddds"), "population"]
    elif metric == "consumption_ratio":
        new_metric = ["sum_dispensed_dids", "sum_prescribed_dids"]
    else:
        new_metric = [metric]
    
    data = get_data([divide_by, variable] if divide_by else variable,
                    new_metric, filters=filters, ascending=ascending)
    
    # Convert to dataframe while changing divide_by to index
        
    new_data = []
    for entry in deepcopy(data): 
        
        if variable == "presc_details":
            entry[variable] = tuple(entry[variable])
        
        if metric in ["sum_prescribed_dids", "sum_dispensed_dids"]:
            days = 0
            for year in years:
                days += 366 if isleap(year) else 365
            entry[metric] = (entry[new_metric[0]] * 1000) / (days * entry[new_metric[1]])
        elif metric == "consumption_ratio":
            entry[metric] = entry[new_metric[0]] / entry[new_metric[1]]

        if divide_by:
            label = entry[divide_by]
            entry[label] = entry[metric]
            del entry[metric]
            del entry[divide_by]
            
        if metric in ["sum_prescribed_dids", "sum_dispensed_dids", "consumption_ratio"]:
            del entry[new_metric[0]]
            del entry[new_metric[1]]
        new_data.append(entry)
        
    print(new_data)
    # Collapse duplicate rows
    df = pd.DataFrame.from_records(new_data, index=variable).groupby(variable).sum()
    
    df.rename(index=label_map[variable][language], inplace=True)
    
    if rel_freq_bars:
        df = df.div(df.sum(axis=1), axis=0) * 100

    # Impose a row order
    if ascending is None:
        df = df.sort_index()
        
    return df

def plot_graph(df, title, kind="bar", x_axis_label="", y_axis_label="",
               plot_colours=None, stacked=False, style=None, 
               x_formatter=None, y_formatter=None, rel_freq_bars=False,
               rel_freq_labels=False, total=False, bar_format = "{:.3f}",
               img_path=None):
    
    if kind == "barh":
        # Swap x and y axis for horizontal bar charts
        x_axis_label, y_axis_label = y_axis_label, x_axis_label
        x_formatter, y_formatter = y_formatter, x_formatter
    
    labels = df.columns.tolist()
    
    if plot_colours is not None: # For custom colours
        plot_colours = [plot_colours[label] if label in plot_colours else "#2E88B6" for label in labels]
    else: # Default colours
        plot_colours = [f"C{i}" for i in range(len(labels))]
           
    axes = df.plot(kind=kind, title=title, rot=0, style=style, stacked=stacked, color=plot_colours)
    
    if len(labels) > 1:
        axes.legend(bbox_to_anchor=(1, 0.5), loc="center left", frameon=False)
    else: # No legend needed if there is only one label
        axes.get_legend().remove()
    
    x_axis, y_axis = axes.get_xaxis(), axes.get_yaxis()
    x_axis.set_label_text(x_axis_label)
    y_axis.set_label_text(y_axis_label)
    
    if kind == "bar":
        y_axis.get_major_formatter().set_scientific(False)
        if len(df.index) > 10: # Rotate x-axis labels ti make them fit
            plt.setp(axes.get_xticklabels(), rotation=45, ha="right")
    else:
        x_axis.get_major_formatter().set_scientific(False)
        axes.invert_yaxis() # Otherwise the order of the bars is reversed
    
    #if x_formatter:
    #    x_axis.set_major_formatter(x_formatter)
    #if y_formatter:
    #    y_axis.set_major_formatter(y_formatter)
    
    df_total = df.sum(axis=1)
    
    if rel_freq_labels:
        
        df_rel = df.div(df_total, axis=0) * 100 if rel_freq_bars else df

        # Iterate through the containers
        for c in axes.containers:
            # Get the current segment label (a string); corresponds to column / legend
            label = eval(c.get_label())
            # Create custom labels with percent
            labels = df_rel[label].round(2).astype(str) + "%"
            # Add the annotation
            axes.bar_label(c, labels=labels, label_type="center", 
                           rotation=0, 
                           fontsize=9)
    
    if total:
        # annotate the top of the bar with the full count
        axes.bar_label(axes.containers[-1], label_type="edge",
                       rotation=0, fontsize=9, fmt=bar_format)
    
    plt.tight_layout()
    plt.draw()
    if img_path is None:
        plt.show()
    else:
        plt.savefig(img_path, bbox_inches="tight")
    
    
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
    ax.axis("equal")  
    plt.title(title)
    plt.show()