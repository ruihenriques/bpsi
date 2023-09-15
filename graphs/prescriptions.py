from utils import *
from itertools import product
from mappings import metric_map, variable_map, label_map
            
def get_prescription_plot(variable, metric, stacked=False, language="EN",
                          ascending=None, divide_by=None, filter=None,
                          rel_freq_bars=False, rel_freq_labels=False, total=False):
    
    if language == "EN":
        by_str, and_str = "by", "and"
    else:
        by_str, and_str = "por", "e"
    
    metric_str = metric_map[language][metric]
    if rel_freq_bars:
        metric_str += " (%)"
        
    variable_str = variable_map[language][variable]
    title = f"{metric_str} {by_str} {variable_str}"
    
    if divide_by:
        divide_by_str = variable_map[language][divide_by]
        title += f" {and_str} {divide_by_str}"
        
    if filter:
        title += " (" + ", ".join(label_map[key][language][str(filter[key])]
                 if key in label_map else str(filter[key]) for key in filter) + ")"
        
    years = filter["year"] if filter and "year" in filter else None
    df = get_prescription_dataframe(variable, metric, language=language,
                                    ascending=ascending, divide_by=divide_by,
                                    rel_freq_bars=rel_freq_bars, filters=filter,
                                    years=years)
    
    plot_graph(df, title, 
               kind="bar",
               x_axis_label=variable_str,
               y_axis_label=metric_str,
               plot_colours=None,
               stacked=stacked, 
               y_formatter=million_formatter,
               rel_freq_bars=rel_freq_bars,
               rel_freq_labels=rel_freq_labels,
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
    #year_filters = [{"year": year} for year in range(min_year, max_year+1)]
    #filters = list({**x, **y} for x, y in product(drug_type_filters, year_filters))
    
    for filter in drug_type_filters:
        get_prescription_plot("drug_name", "user_count", stacked=True,
                              ascending=None, divide_by="year",
                              filter=filter, rel_freq_bars=True,
                              rel_freq_labels=True)