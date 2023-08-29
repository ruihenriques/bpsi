from utils import *

def plot_prescriptions_by_gender_and_age():
    plot_colours = {"M": "#2E88B6", "F": "#EFA7AC"}
    for metric in ["prescription_count", "sum_regular_price", "sum_copayment"]:
        df, gendered_df = get_two_variable_pie_prescription_dataframe(["gender", "age_group"], metric, "gender", as_float=True)
        print(df)

def plot_prescriptions_by_gender_and_age_pie():
    plot_colours = {"M": "#2E88B6", "F": "#EFA7AC"}
    for metric in ["prescription_count", "sum_regular_price", "sum_copayment"]:
        df, gendered_df = get_two_variable_pie_prescription_dataframe(["gender", "age_group"], metric, "gender", as_float=True)
        plot_two_layer_pie_chart(df, gendered_df, metric, plot_colours, "adfg")

    
if __name__ == "__main__":
    #df = get_prescription_dataframe(["drug_type", "year"], "prescription_count", "drug_type")
    #plot_line_graph(df, "Prescriptions by Drug Type", "line", y_formatter=million_formatter)
    plot_prescriptions_by_gender_and_age()