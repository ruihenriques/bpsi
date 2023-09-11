from utils import *
from itertools import product
            
plot_colours = {"M": "#2E88B6", "F": "#EFA7AC", "-1": "orange"}

def get_prescription_plot(variable, metric, 
                          ascending=None, divide_by=None, filter=None,
                          rel_freq=False, total=False):
    title = f"{column_to_title[metric]} by {column_to_title[variable]}"
    if divide_by:
        title += f" and {column_to_title[divide_by]}"
    if filter:
        title += " (" + ", ".join(str(f) for f in filter.values()) + ")"
    df = get_prescription_dataframe(variable, metric, ascending=ascending,
                                    divide_by=divide_by, filters=filter)
    plot_graph(df, title, 
               kind="bar",
               x_axis_label=column_to_title[variable],
               y_axis_label=column_to_title[metric],
               plot_colours=plot_colours,
               stacked=True, 
               y_formatter=million_formatter,
               rel_freq=rel_freq, 
               total=total)

def get_all_data(min_year, max_year):
    metrics = ["prescription_count", "sum_regular_price", "sum_copayment"]
    variables = ["nuts2", "district", "drug_name", "drug_type"]
    
    # Slower than making just one request and breaking it down 
    # into separate dataframes but it's easier to program and understand
    drug_type_filters = [{"drug_type": type} for type in ["Antidepressivo", "Antipsicótico", "Benzodiazepina"]]
    year_filters = [{"year": year} for year in range(min_year, max_year+1)]
    filters = list({**x, **y} for x, y in product(drug_type_filters, year_filters))
    
    divide_by = "gender"
    for filter in year_filters:
        get_prescription_plot("drug_type", "user_count", divide_by=divide_by, filter=filter)
    
    for variable in variables:
        for metric in metrics:
            for filter in filters:
                get_prescription_plot(variable, metric, divide_by=divide_by,
                                      ascending=None if variable == "age_group" else False,
                                      filter=None if variable in ["drug_name", "drug_type"] else filter)

if __name__ == "__main__":
    min_year, max_year = 2016, 2019
    drug_type_filters = [{"drug_type": type} for type in ["Antidepressivo", "Antipsicótico", "Benzodiazepina"]]
    year_filters = [{"year": year} for year in range(min_year, max_year+1)]
    filters = list({**x, **y} for x, y in product(drug_type_filters, year_filters))
    
    for filter in filters:
        get_prescription_plot("district", "prescription_count",
                              ascending=None, divide_by="gender",
                              filter=filter, total=True)