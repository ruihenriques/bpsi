from utils import *

def plot_prescriptions_by_gender_and_age():
    plot_colours = {"M": "#2E88B6", "F": "#EFA7AC"}
    metrics = ["prescription_count", "sum_regular_price", "sum_copayment"]
    for metric in metrics:
        df = get_prescription_dataframe(["gender", "age_group"], metric, "gender")
        plot_graph(df, f"{column_to_title[metric]} by {column_to_title['age_group']} and {column_to_title['gender']}",
                   "bar",
                   x_axis_label=column_to_title["age_group"],
                   y_axis_label=column_to_title[metric],
                   plot_colours=plot_colours,
                   stacked=True, 
                   y_formatter=million_formatter)
    
if __name__ == "__main__":
    #df = get_prescription_dataframe(["drug_type", "year"], "prescription_count", "drug_type")
    #plot_line_graph(df, "Prescriptions by Drug Type", "line", y_formatter=million_formatter)
    plot_prescriptions_by_gender_and_age()