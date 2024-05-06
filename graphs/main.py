from data import PrescriptionInfo, PrescriptionInfoConsumptionRatio, PopulationDemographicsInfo, UsersInfoByDrugClass, UsersInfoByDrugName
from plot import BarPlot, Regressor
from calendar import isleap
from mappings import gender_plot_colours
from utils import convert_to_iterable
import pandas as pd
import numpy as np
                
def normalise_data(data, pop_data, divide_by, regression, variable):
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

    diff_df_levels = list(set(data.index.names) - set(normalisation_ratio.index.names))
    
    if len(diff_df_levels) > 0:
        data = data.unstack(diff_df_levels)
    
    normalisation_ratio = normalisation_ratio.reorder_levels(data.index.names)
    normalisation_ratio = normalisation_ratio[normalisation_ratio.index.isin(data.index)]
    
    if len(diff_df_levels) > 0:
        data = data.stack(diff_df_levels)
    
    normalisation_ratio.columns = data.columns
    
    data_total = data.mul(normalisation_ratio, fill_value=1).groupby(level=list(set([variable, "year"] + divide_by))).sum()
    if regression:
        data = data.mul(normalisation_ratio, fill_value=1).groupby(level=list(set(["age_group", "year"] + divide_by))).sum()
        x = data_total.groupby(level=list(set([variable, "year"]))).sum() \
                        .assign(gender="Total").set_index("gender", append=True) \
                        .reorder_levels(data_total.index.names) # Needed because otherwise Pandas orders randomly
        data_total = pd.concat([data_total, x])
        return data, data_total
 
    return data_total, None

def extrapolate_drug(data, missing_drug, year_filters, age_group_filters, metric, variable, normalise_by, divide_by, df_vars):
    #Missing drugs
    drug_filters = {"drug_name": missing_drug}
    
    extra_filters = {**drug_filters, **year_filters, **age_group_filters}
    if metric == "consumption_ratio":
        extra_info = PrescriptionInfoConsumptionRatio(variable, extra_variables=normalise_by, filters=extra_filters, divide_by=divide_by)
    else:
        extra_info = PrescriptionInfo(metric, variable, extra_variables=normalise_by, filters=extra_filters, divide_by=divide_by)
    extra_data = extra_info.get_dataframe()
    
    # Set up dataframe to create a column for each combination of values
    # This way, the dataframe will only get a row per year
    # fillna(0) to treat missing values as 0
    extra_data = extra_data.pivot(index="year", columns=list(set(df_vars) - {"year"})).fillna(0)
    
    # Extrapolation via linear regression
    regressors = [Regressor(extra_data.index.to_list(), extra_data[y].to_list()) for y in extra_data.columns.values]
    slopes = []
    for regressor in regressors:
        slopes.append(regressor.get_slope())
    extra_data.loc[2019] = extra_data.loc[2020] - slopes 
    extra_data = extra_data.loc[[2019]] \
                        .stack(list(set(df_vars) - {"year"})) \
                        .reset_index().set_index(df_vars)
    
    # To avoid negative values in extrapolation
    extra_data_num = extra_data._get_numeric_data()
    extra_data_num[extra_data_num < 0] = 0
    
    data = data.add(extra_data, fill_value=0)
    
    return data

def ddds_to_dids(data, pop_data, district=False):
    if district:
        pop_data = pop_data.groupby(level=["year", "district"]).sum()
    else:
        pop_data = pop_data.groupby(level="year").sum()
    pop_data = pop_data.reset_index(level="year")
    pop_data["population"] *= pop_data["year"].apply(lambda year: 365 + isleap(year))
    pop_data = pop_data.set_index("year", append=district)
    pop_data.columns = data.columns
    data = (data * 1000) / pop_data
    data = data.loc[:, data.any()]
    data = data.loc[(~ data.isin((0, np.inf))).any(axis=1)]
    return data

def get_regression(old_df, metric, variable, drug_class_file_name, total=False):
    df = old_df.unstack("gender") if total else old_df.unstack("age_group")
    data_rel = df.div(df.iloc[0])
    regressors = [Regressor(data_rel.index.to_list(), data_rel[y].to_list()) for y in data_rel.columns.values]
    slopes, slope_p_values, slope_confidence_intervals, r_squared_values = [], [], [], []
    for regressor in regressors:
        slopes.append(regressor.get_slope())
        slope_p_values.append(regressor.get_slope_p_value())
        slope_confidence_intervals.append(regressor.get_slope_confidence_interval(0.95))
        r_squared_values.append(regressor.get_r_squared())
    df = df.round(4)
    df.loc["slope"] = slopes
    df.loc["slope_p_value"] = slope_p_values
    df.loc["slope_confidence_interval"] = slope_confidence_intervals
    df.loc["r_squared_value"] = r_squared_values
    df = df.transpose()
    if total:
        drug_class_file_name += "_total"
    df.to_csv(f"../results/" + metric + "_" + variable + "_" + drug_class_file_name + ".csv")
         
def get_dataframe(metric, variable, min_year, max_year,
                  normalise_by, divide_by, bar_format,
                  total, regression, ascending,
                  fix_missing_values, missing_drugs,
                  full_filter, year_filters, age_group_filters):
    print(full_filter)
    df_vars = list(set([variable] + normalise_by + divide_by))
        
    if metric == "consumption_ratio":
        info = PrescriptionInfoConsumptionRatio(variable, extra_variables=normalise_by, filters=full_filter, divide_by=divide_by)
    else:
        info = PrescriptionInfo(metric, variable, extra_variables=normalise_by, filters=full_filter, divide_by=divide_by, ascending=ascending)
    
    data = info.get_dataframe()
    data = data.set_index(df_vars)
    
    if fix_missing_values and min_year <= 2019 <= max_year and full_filter["drug_class"] in missing_drugs:
        for missing_drug in missing_drugs[full_filter["drug_class"]]:
            data = extrapolate_drug(data, missing_drug, year_filters, age_group_filters, metric, variable, normalise_by, divide_by, df_vars)
    
    is_metric_dids = metric in ["sum_dispensed_dids", "sum_prescribed_dids"]
    
    if normalise_by != [] or is_metric_dids:
        pop_info = PopulationDemographicsInfo(normalise_by, filters=year_filters, divide_by=divide_by)
        pop_data = pop_info.get_dataframe().set_index(normalise_by + divide_by)
        
    data_total = None
    
    if normalise_by != []:
        data, data_total = normalise_data(data, pop_data, divide_by, regression, variable)

    if is_metric_dids:
        data = ddds_to_dids(data, pop_data, district = "dids" in metric and variable == "district")
        if regression:
            data_total = ddds_to_dids(data_total, pop_data)
        
    data = info.reshape_dataframe(data, regression=regression)
    
    return data, data_total
                
def get_plot(metric, variable, min_year, max_year, 
             normalise=False, divide_by=None, bar_format="{:.4f}",
             total=False, regression=False, ascending=None,
             fix_missing_values=False, average=False):
    
    missing_drugs = {"Antipsicótico": ["Clozapina", "Cariprazina"],
                     "Benzodiazepina ou similar": ["Zolpidem"]}
    
    if average:
        assert min_year == max_year and variable == "district"
    
    if min_year == max_year and max_year < 2020:
        drug_classes = ["Antidepressivo", "Antipsicótico", "Benzodiazepina ou similar"]
    else:
        drug_classes = ["Antidepressivo", "Antipsicótico", "Benzodiazepina ou similar", "Outros", "Estabilizador de humor"]
        
    non_minor_age_groups = ["18-29", "30-39", "40-49", "50-59", "60-69", "70-79", "80+"]
    drug_class_filters = [{"drug_class": class_} for class_ in drug_classes]
    year_filters = {"year": list(range(min_year, max_year+1))}
    age_group_filters = {"age_group": non_minor_age_groups}
    filters = list({**x, **year_filters, **age_group_filters} for x in drug_class_filters)
    divide_by = convert_to_iterable(divide_by)
    normalise_by = ["year", "age_group", "district"] if normalise else []
    
    for filter in filters:
        
        data, data_total = get_dataframe(metric, variable, min_year, max_year,
                                         normalise_by, divide_by, bar_format,
                                         total, regression, ascending,
                                         fix_missing_values, missing_drugs,
                                         filter, year_filters, age_group_filters)
        
        drug_class_file_name = filter["drug_class"].replace("/", "_")
        if min_year == max_year:
            drug_class_file_name += "_" + str(min_year)
        
        if regression:
            get_regression(data, metric, variable, drug_class_file_name)
            get_regression(data_total, metric, variable, drug_class_file_name, total=True)
        else:
            if average:
                average_value_df, _ = get_dataframe(metric, "year", min_year, max_year,
                                                    normalise_by, divide_by, bar_format,
                                                    total, regression, ascending,
                                                    fix_missing_values, missing_drugs,
                                                    filter, year_filters, age_group_filters)
                
                # Convert from dataframe to the single value
                average_value = average_value_df.values.sum()
                
            else:
                average_value = None
            
            plot = BarPlot(metric, variable, filters=filter, stacked=True, 
                           plot_colours=gender_plot_colours, total=total, 
                           bar_format=bar_format, kind="bar", average=average_value)
            plot.plot_graph(data, img_path="../results/" + metric + "_" + variable + "_" + drug_class_file_name)
        
def get_users_plot(variable, divide_by=None):
    drug_classes = ["Antidepressivo", "Antipsicótico", "Benzodiazepina ou similar", "Outros", "Estabilizador de humor"]
    if variable == "drug_class":
        class_ = UsersInfoByDrugClass
        filters = [{"drug_class": drug_classes}]
    else:
        class_ = UsersInfoByDrugName
        filters = [{"drug_class": class_} for class_ in drug_classes]
    for filter in filters:
        info = class_(variable, divide_by=divide_by, filters=filter, ascending=False)
        data = info.get_dataframe().set_index([variable] + convert_to_iterable(divide_by))
        plot_filter = filter if len(filters) > 1 else None
        plot = BarPlot("user_count", variable, filters=plot_filter)
        path = "../results/" + "user_count" + "_" + variable
        if plot_filter is not None:
            path += "_" + filter["drug_class"].replace("/","_")
        data = info.reshape_dataframe(data)
        plot.plot_graph(data, img_path=path)
        


if __name__ == "__main__":
    #get_plot("sum_dispensed_dids", "year", 2019, 2022, normalise=True, divide_by="gender", regression=True, fix_missing_values=True)
    #get_plot("sum_dispensed_dids", "year", 2019, 2022, normalise=True, divide_by="gender", total=True, fix_missing_values=True)
    #get_plot("prescription_count", "year", 2019, 2022, divide_by="gender", bar_format="%d", total=True)
    #get_plot("sum_regular_price", "year", 2019, 2022, divide_by="gender", bar_format="{:.2f}", total=True, fix_missing_values=True)
    #get_plot("sum_copayment", "year", 2019, 2022, divide_by="gender", bar_format="{:.2f}", total=True, fix_missing_values=True)
    #get_plot("sum_dispensed_dids", "age_group", 2022, 2022, divide_by="gender", normalise=True, total=True)
    #get_plot("sum_dispensed_dids", "spec_group", 2022, 2022, divide_by="gender", normalise=True, total=True, ascending=False)
    get_plot("sum_dispensed_dids", "district", 2022, 2022, divide_by="gender", normalise=True, total=True, average=True, ascending=False)
    get_plot("sum_dispensed_dids", "drug_name", 2022, 2022, divide_by="gender", normalise=True, total=True, ascending=False)
    #get_users_plot("drug_class", "year")
    #get_users_plot("drug_name", "year")