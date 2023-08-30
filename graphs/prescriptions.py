from utils import *
from copy import deepcopy
            
plot_colours = {"M": "#2E88B6", "F": "#EFA7AC"}

def plot_prescriptions_by_gender():
    metrics = ["prescription_count", "sum_regular_price", "sum_copayment"]
    variables = ["age_group", "nuts2", "district", "drug_name"]
    
    # Slower than making just one request and breaking it down 
    # into separate dataframes but it's easier to program and understand
    filters = [None] + [{"drug_type": type} for type in ["Antidepressivo", "Antipsicótico", "Benzodiazepina"]]
    
    for variable in variables:
        for metric in metrics:
            for filter in filters:
                if not filter and variable == "drug_name":
                    continue
                drug_type_str = f" ({filter['drug_type']})" if filter else ""
                df = get_prescription_dataframe(["gender"] + [variable], metric, "gender", filters=deepcopy(filter))
                plot_graph(df, f"{column_to_title[metric]} by {column_to_title[variable]} and {column_to_title['gender']}{drug_type_str}",
                           "bar",
                           x_axis_label=column_to_title[variable],
                           y_axis_label=column_to_title[metric],
                           plot_colours=plot_colours,
                           stacked=True, 
                           y_formatter=million_formatter)

if __name__ == "__main__":
    #df = get_prescription_dataframe(["drug_type", "year"], "prescription_count", "drug_type")
    #plot_line_graph(df, "Prescriptions by Drug Type", "line", y_formatter=million_formatter)
    plot_prescriptions_by_gender()