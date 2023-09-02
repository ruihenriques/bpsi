from utils import *
            
plot_colours = {"M": "#2E88B6", "F": "#EFA7AC"}

def get_prescription_plot(variable, metric, ascending=None, gendered=False, filters=[None]):
    for filter in filters:
        if not filter and variable == "drug_name":
            continue
        
        drug_type_str = f" ({filter['drug_type']})" if filter else ""
        df = get_prescription_dataframe([variable], metric, ascending=ascending,
                                        x_axis="gender" if gendered else None, filters=filter)
        plot_graph(df,
                   f"{column_to_title[metric]} by {column_to_title[variable]} and {column_to_title['gender']}{drug_type_str}",
                   "bar",
                   x_axis_label=column_to_title[variable],
                   y_axis_label=column_to_title[metric],
                   plot_colours=plot_colours,
                   stacked=True, 
                   y_formatter=million_formatter)

if __name__ == "__main__":
    metrics = ["prescription_count", "sum_regular_price", "sum_copayment"]
    variables = ["nuts2", "district", "drug_name", "drug_type"]
    
    # Slower than making just one request and breaking it down 
    # into separate dataframes but it's easier to program and understand
    filters = [None] + [{"drug_type": type} for type in ["Antidepressivo", "Antipsicótico", "Benzodiazepina"]]
    gendered = True
    
    for variable in variables:
        for metric in metrics:
            get_prescription_plot(variable, metric, gendered=gendered, ascending=None if variable == "age_group" else False,
                                  filters=[None] if variable in ["drug_name", "drug_type"] else filters)
            
    get_prescription_plot("year", "user_count", gendered=True)