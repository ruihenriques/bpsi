from utils import *

def plot_prescriptions_by_gender_and_age_pie():
    plot_colours = {"M": "#2E88B6", "F": "#EFA7AC"}
    for metric in ["prescription_count", "sum_regular_price", "sum_copayment"]:
        df, gendered_df = get_two_variable_pie_prescription_dataframe(["gender", "age_group"], metric, "gender")
        plot_two_layer_pie_chart(df, gendered_df, metric, plot_colours, "adfg")