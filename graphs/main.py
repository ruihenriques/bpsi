from data import PrescriptionInfo, PrescriptionInfoConsumptionRatio, PopulationDemographicsInfo, UsersInfoByDrugClass, UsersInfoByDrugName
from plot import BarPlot, Regressor
from calendar import isleap
from mappings import gender_plot_colours
from utils import convert_to_iterable
                
drug_classes = ["Antidepressivo", "Antipsicótico", "Benzodiazepina", "Zolpidem", "Estabilizador De Humor", "Lítio"]
non_minor_age_groups = ["18-29", "30-39", "40-49", "50-59", "60-69", "70-79", "80+"]

def get_prescription_plot(metric, variable, min_year, max_year, normalise=False, divide_by=None, bar_format="{:.3f}", total=False, regression=False, ascending=None):
    drug_class_filters = [{"drug_class": class_} for class_ in drug_classes]
    year_filters = [{"year": list(range(min_year, max_year+1))}]
    age_group_filters = [{"age_group": non_minor_age_groups}]
    filters = list({**x, **y, **z} for x in drug_class_filters for y in year_filters for z in age_group_filters)
    divide_by = convert_to_iterable(divide_by)
    normalise_by = ["year", "age_group", "district"] if normalise else []
    
    for filter in filters:
        
        df_vars = list(set([variable] + normalise_by + divide_by))
        
        if metric == "consumption_ratio":
            info = PrescriptionInfoConsumptionRatio(variable, extra_variables=normalise_by, filters=filter, divide_by=divide_by)
        else:
            info = PrescriptionInfo(metric, variable, extra_variables=normalise_by, filters=filter, divide_by=divide_by, ascending=ascending)
        data = info.get_dataframe()
        data = data.set_index(df_vars)
        
        is_metric_dids = metric in ["sum_dispensed_dids", "sum_prescribed_dids"]
        
        if normalise or is_metric_dids:
            pop_info = PopulationDemographicsInfo(normalise_by, filters=year_filters[0], divide_by=divide_by)
            pop_data = pop_info.get_dataframe().set_index(normalise_by + divide_by)
            
        if normalise:
            
            # Get population distribution by district
            # For each district, divide each age group's population by its total
            pop_data_by_district = pop_data.groupby(level=list(set(["district", "year"] + divide_by)), axis=0).sum()
            frac_pop_data_by_district_and_age_group = pop_data.div(pop_data_by_district)
            # Get population distribution at the national level
            # For each age group, divide its population by the total population
            national_pop_data = pop_data_by_district.groupby(level=list(set(["year"] + divide_by)), axis=0).sum()
            national_pop_data_by_age_group = pop_data.groupby(level=list(set(["age_group", "year"] + divide_by)), axis=0).sum()
            frac_national_pop_data_by_age_group = national_pop_data_by_age_group.div(national_pop_data)

            # This way, we can divide the national ratio by each district's age group ratio
            # Values with unknown districts are not normalised (ratio = 1)
            normalisation_ratio = frac_national_pop_data_by_age_group \
                                    .div(frac_pop_data_by_district_and_age_group) \
                                    .fillna(1)
            
            normalisation_ratio.columns = data.columns
            data_total = data.mul(normalisation_ratio).groupby(level=list(set([variable, "year"] + divide_by))).sum()
            if regression:
                data = data.mul(normalisation_ratio).groupby(level=list(set(["age_group", "year"] + divide_by))).sum()
            else:
                data = data_total
            
        if is_metric_dids:
            pop_data = pop_data.groupby(level="year").sum()
            pop_data["population"] *= pop_data.index.map(lambda year: 365 + isleap(year))
            data.drop(columns="I", inplace=True, errors="ignore")
            pop_data.columns = data.columns
            data = (data * 1000) / pop_data
            data = data.loc[(data != 0).any(axis=1)]
                
        drug_class_file_name = filter["drug_class"].replace("/", "_")
        if min_year == max_year:
            drug_class_file_name += "_" + str(min_year)
            
        if regression:
            data_total = info.reshape_dataframe(data_total)
            
        data = info.reshape_dataframe(data, regression=True)
        
        if regression:
            get_regression(data, metric, variable, drug_class_file_name)
            get_regression(data_total, metric, variable, drug_class_file_name + "_total")
        else:
            plot = BarPlot(metric, variable, filters=filter, stacked=True, plot_colours=gender_plot_colours, total=total, bar_format=bar_format)
            plot.plot_graph(data, img_path="../results/" + metric + "_" + variable + "_" + drug_class_file_name)

def get_regression(old_df, metric, variable, drug_class_file_name):
    df = old_df.reset_index().set_index("year")
    data_rel = df.div(df.iloc[0])
    df = df.round(4)
    regressors = [Regressor(data_rel.index.to_list(), data_rel[y].to_list()) for y in data_rel.columns.values]
    slopes, slope_p_values, slope_confidence_intervals, r_squared_values = [], [], [], []
    for regressor in regressors:
        slopes.append(regressor.get_slope())
        slope_p_values.append(regressor.get_slope_p_value())
        slope_confidence_intervals.append(regressor.get_slope_confidence_interval(0.95))
        r_squared_values.append(regressor.get_r_squared())
    df.loc["slope"] = slopes
    df.loc["slope_p_value"] = slope_p_values
    df.loc["slope_confidence_interval"] = slope_confidence_intervals
    df.loc["r_squared_value"] = r_squared_values
    df = df.transpose()
    df.to_csv(f"../results/" + metric + "_" + variable + "_" + drug_class_file_name + ".csv")
        
def get_users_plot(variable, divide_by=None):
    
    if variable == "drug_class":
        class_ = UsersInfoByDrugClass
        filters = [{"drug_class": drug_classes}]
    else:
        class_ = UsersInfoByDrugName
        filters = [{"drug_class": class_} for class_ in drug_classes]
    for filter in filters:
        info = class_(variable, divide_by=divide_by, filters=filter, ascending=False)
        data = info.get_dataframe()
        plot_filter = filter if len(filters) > 1 else None
        plot = BarPlot("user_count", variable, filters=plot_filter)
        path = "../results/" + "user_count" + "_" + variable
        if plot_filter is not None:
            path += "_" + filter["drug_class"].replace("/","_")
        plot.plot_graph(data, img_path=path)
        


if __name__ == "__main__":
    get_prescription_plot("sum_dispensed_dids", "year", 2019, 2022, normalise=True, divide_by="gender", regression=True)
    #get_prescription_plot("sum_dispensed_dids", "year", 2019, 2022, normalise=True, divide_by="gender", total=True)
    #for year in range(2019, 2023):
    #    get_prescription_plot("sum_dispensed_dids", "age_group", year, year, normalise=True, total=True)
    #for year in range(2019, 2023):
    #    get_prescription_plot("sum_dispensed_dids", "med_specialty", year, year, normalise=True, total=True)
    #get_prescription_plot("sum_dispensed_dids", "med_specialty", 2019, 2022, normalise=True, divide_by="gender")
    #get_prescription_plot("prescription_count", "year", 2019, 2022, divide_by="gender", bar_format="%d", total=True)
    #get_prescription_plot("sum_regular_price", "year", 2019, 2022, divide_by="gender", bar_format="{:.2f}", total=True)
    #get_prescription_plot("sum_copayment", "year", 2019, 2022, divide_by="gender", bar_format="{:.2f}", total=True)
    #get_users_plot("drug_class", "year")
    #get_users_plot("drug_name", "year")