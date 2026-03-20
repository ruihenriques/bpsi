from data import PrescriptionInfo, PrescriptionInfoConsumptionRatio, \
                 UsersInfoByDrugClass, UsersInfoByDrugName, \
                 PolypharmacyInfo, PolypharmacyUsersInfo, \
                 TimePolypharmacyInfo, TimePolypharmacyUsersInfo, \
                 PopulationDemographicsInfo, PolypharmacyCombinations
from plot import BarPlot, Regressor, Graph
from calendar import isleap
from mappings import gender_plot_colours
from utils import convert_to_iterable
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

non_minor_age_groups = ["18-29", "30-39", "40-49", "50-59", "60-69", "70-79", "80+"]
                
def normalise_data(data, pop_data, divide_by, regression, variable, extra_variables):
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
    
    data_total = data.mul(normalisation_ratio, fill_value=1).groupby(level=list(set([variable, "year"] + divide_by + extra_variables))).sum()
    if regression:
        data = data.mul(normalisation_ratio, fill_value=1).groupby(level=list(set(["age_group", "year"] + divide_by + extra_variables))).sum()
        x = data_total.groupby(level=list(set([variable, "year"] + extra_variables))).sum() \
                        .assign(gender="Total").set_index("gender", append=True) \
                        .reorder_levels(data_total.index.names) # Needed because otherwise Pandas orders randomly
        data_total = pd.concat([data_total, x])
        return data, data_total
 
    return data_total, None

def extrapolate_drug(data, missing_drug, year_filters, age_group_filters, metric, variable, normalise_by, divide_by, df_vars):
    # Missing drugs
    drug_filters = {"drug_name": missing_drug}
    
    extra_filters = {**drug_filters, **year_filters, **age_group_filters}
    if metric == "consumption_ratio":
        extra_info = PrescriptionInfoConsumptionRatio(variable, normalise_by=normalise_by, filters=extra_filters, divide_by=divide_by)
    else:
        extra_info = PrescriptionInfo(metric, variable, normalise_by=normalise_by, filters=extra_filters, divide_by=divide_by)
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
    
    for i in range(4):
        extra_data.loc[2019-i] = extra_data.loc[2020-i] - slopes

    extra_data = extra_data.loc[[2019,2016]].stack(list(set(df_vars) - {"year"})) \
                        .reset_index().set_index(df_vars)
    
    # To avoid negative values in extrapolation
    extra_data_num = extra_data._get_numeric_data()
    extra_data_num[extra_data_num < 0] = 0
    
    data = data.add(extra_data_num, fill_value=0)    
    return data

def ddds_to_dids(data, pop_data, extra=None):
    if extra is not None:
        pop_data = pop_data.groupby(level=["year", extra]).sum()
    else:
        pop_data = pop_data.groupby(level="year").sum()
    pop_data = pop_data.reset_index(level="year")
    pop_data["population"] *= pop_data["year"].apply(lambda year: 365 + isleap(year))
    pop_data = pop_data.set_index("year", append=extra)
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
    df.to_csv("../results/" + "_".join([metric, variable, drug_class_file_name]) + ".csv")
         
def get_dataframe(info, metric, variable, min_year, max_year,
                  normalise_by, divide_by, bar_format,
                  full_filter, year_filters, age_group_filters,
                  regression=False, missing_drugs={}, extra_variables=[]):
    
    df_vars = list(set([variable] + normalise_by + divide_by + extra_variables))
            
    data = info.get_dataframe()
    data = data.set_index(df_vars)
    
    if min_year <= 2019 <= max_year and "drug_class" in full_filter and full_filter["drug_class"] in missing_drugs:
        for missing_drug in missing_drugs[full_filter["drug_class"]]:
            data = extrapolate_drug(data, missing_drug, year_filters, age_group_filters, metric, variable, normalise_by, divide_by, df_vars)
    
    is_metric_dids = "dids" in metric
    
    if normalise_by != [] or is_metric_dids:
        pop_info = PopulationDemographicsInfo(normalise_by, filters=year_filters, divide_by=divide_by)
        pop_data = pop_info.get_dataframe().set_index(list(set(normalise_by + divide_by)))
        
    data_total = None
    
    if normalise_by != []:
        data, data_total = normalise_data(data, pop_data, divide_by, regression, variable, extra_variables)
    if is_metric_dids:
        if "dids" in metric and variable in ["district", "age_group"]:
            data = ddds_to_dids(data, pop_data, extra=variable)
        else:
            data = ddds_to_dids(data, pop_data)
        if regression:
            data_total = ddds_to_dids(data_total, pop_data)
    
    data = info.reshape_dataframe(data)
    return data, data_total
                
def get_prescription_trends_plot(metric, variable, min_year, max_year,
             normalise=False, divide_by=None, bar_format="{:.4f}",
             total=False, regression=False, ascending=None, stacked=True,
             fix_missing_values=False, average=False, large=False,
             extra_variables=[]):
    
    missing_drugs = {"Antipsicótico": ["Clozapina", "Cariprazina"],
                     "Benzodiazepina ou similar": ["Zolpidem"]} \
                    if fix_missing_values else {}
    
    if average:
        assert min_year == max_year and variable == "district"
    
    if min_year == max_year and max_year < 2020:
        drug_classes = ["Antidepressivo", "Antipsicótico", "Benzodiazepina ou similar"]
    else:
        drug_classes = ["Antidepressivo", "Antipsicótico", "Benzodiazepina ou similar", "Pregabalina", "Estabilizador de humor"]
        
    drug_class_filters = [{"drug_class": class_} for class_ in drug_classes]
    year_filters = {"year": list(range(min_year, max_year + 1))}
    age_group_filters = {"age_group": non_minor_age_groups}
    gender_filters = {"gender": ["M", "F"]}
    filters = list({**x, **year_filters, **age_group_filters, **gender_filters} for x in drug_class_filters)
    divide_by = convert_to_iterable(divide_by)
    normalise_by = ["year", "age_group", "gender", "district"] if normalise else []
    metric_ = "user_count" if "users" in metric else metric
    
    for filter in filters:
        
        match metric:
            case "consumption_ratio":
                info = PrescriptionInfoConsumptionRatio(variable, normalise_by=normalise_by,
                                                        filters=filter, divide_by=divide_by)
            case "users_drug_name":
                info = UsersInfoByDrugName(variable, divide_by=divide_by,
                                           filters={k: filter[k] for k in ["drug_class", "gender", "year"] if k in filter}, ascending=False)
            case "users_drug_class":
                info = UsersInfoByDrugClass(variable, divide_by=divide_by,
                                            filters={k: filter[k] for k in ["drug_class", "gender", "year"] if k in filter})
            case _:
                info = PrescriptionInfo(metric, variable, normalise_by=normalise_by,
                                        filters=filter, divide_by=divide_by, ascending=ascending,
                                        extra_variables=extra_variables)
        
        
        data, data_total = get_dataframe(info, metric, variable, min_year, max_year,
                                         normalise_by, divide_by, bar_format,
                                         filter, year_filters, age_group_filters,
                                         regression=regression, missing_drugs=missing_drugs)
        
        drug_class_file_name = filter["drug_class"].replace("ó","o")
        if min_year == max_year:
            drug_class_file_name += "_" + str(min_year)
        
        if regression:
            get_its(data, metric, variable, drug_class_file_name)
            get_regression(data, metric, variable, drug_class_file_name)
            get_regression(data_total, metric, variable, drug_class_file_name, total=True)
            
        else:
            if average:
                
                average_value_df, _ = get_dataframe(info, metric, "year", min_year, max_year,
                                                    normalise_by, divide_by, bar_format,
                                                    filter, year_filters, age_group_filters,
                                                    missing_drugs=missing_drugs,
                                                    extra_variables=["district"])
                
                # Convert from dataframe to the single value
                average_value = average_value_df.values.sum()
                
            else:
                average_value = None

            plot = BarPlot(metric_, variable, filters=filter, stacked=stacked, 
                           plot_colours=gender_plot_colours if divide_by == ["gender"] else None,
                           total=total, large=large, kind="bar",
                           bar_format=bar_format, average=average_value)
            plot.plot_graph(data, img_path="../results/" + "_".join([metric_, variable, drug_class_file_name]))            

def get_its(old_df, metric, variable, drug_class_file_name):
    df = old_df.reset_index().melt(id_vars=['year', 'age_group'], 
                value_vars=['F', 'M'],
                var_name='gender', 
                value_name='DID')
    df['time'] = df['year'] - 2016
    df['pandemic'] = (df['year'] >= 2020).astype(int)
    df['time_after_pandemic'] = df['year'].apply(lambda y: y - 2019 if y >= 2020 else 0)
    
    with open("../results/" + "_".join([metric, variable, drug_class_file_name]) + ".txt", "w") as f:
        model = smf.ols('DID ~ time + pandemic + time_after_pandemic + age_group + gender', data=df).fit()
        f.write(str(model.summary()))
    
    with open("../results/" + "_".join([metric, variable, drug_class_file_name]) + "_total.txt", "w") as f:
        model_int = smf.ols(
            "DID ~ time + pandemic + time_after_pandemic + C(age_group) + C(gender) * (pandemic + time_after_pandemic)", 
            data=df
        ).fit()
        f.write(str(model_int.summary()))

def get_prescription_polypharmacy_plot(type, metric, variable, min_year, max_year,
                          use_threshold=False, divide_by=None, stacked=True, total=False,
                          bar_format="{:.4f}", large=False, normalise=False, output="plot",
                          ascending=None, extra_variables=[]):
    
    year_filters = {"year": list(range(min_year, max_year + 1))}
    age_group_filters = {"age_group": non_minor_age_groups}
    gender_filters = {"gender": ["M", "F"]}

    if "same-class" in type:
        drug_classes = ["Antidepressivo", "Antipsicótico", "Benzodiazepina ou similar", "Estabilizador de humor"]
        drug_class_filters = [{"drug_class": class_} for class_ in drug_classes]
        
        if use_threshold:
            threshold = {"count_prescribed_drugs__gte": 3}
            filters = list({**x, **year_filters, **age_group_filters, **gender_filters, **threshold} for x in drug_class_filters)
        else:
            filters = list({**x, **year_filters, **age_group_filters, **gender_filters} for x in drug_class_filters)
            
    else:
        if use_threshold:
            if "multi-class" in type:
                threshold = {"count_prescribed_drug_classes__gte": 3}
            else:
                threshold = {"count_prescribed_drugs__gte": 4}
            filters = [{**year_filters, **age_group_filters, **gender_filters, **threshold}]
        else:
            filters = [{**year_filters, **age_group_filters, **gender_filters}]
    
    divide_by = convert_to_iterable(divide_by)
    normalise_by = ["year", "age_group", "gender", "district"] if normalise else []
    metric_ = "user_count" if "users" in metric else metric
    
    for filter in filters:
        
        if variable.startswith("prescribed_drug"):
            info = PolypharmacyCombinations(metric, variable, type, filters=filter, ascending=ascending)
            
        elif metric == "user_count":
            info = PolypharmacyUsersInfo(variable, type,
                                            filters={k: filter[k] for k in ["drug_class", "gender", "year"] if k in filter}, divide_by=divide_by)
            
        else:
            info = PolypharmacyInfo(metric, variable, type, filters=filter,
                                    divide_by=divide_by, ascending=ascending,
                                    normalise_by=convert_to_iterable(normalise_by),
                                    extra_variables=convert_to_iterable(extra_variables))
        
        data, _ = get_dataframe(info, metric, variable, min_year, max_year,
                                         normalise_by, divide_by, bar_format,
                                         filter, year_filters, age_group_filters,
                                         extra_variables=extra_variables)
                
        drug_class_file_name = filter["drug_class"].replace("ó","o") if "same-class" in type else ""
        
        if min_year == max_year:
            drug_class_file_name += "_" + str(min_year)
            
        if output == "plot":
            plot = BarPlot(metric_, variable, filters=filter, stacked=stacked, 
                           plot_colours=gender_plot_colours if divide_by == ["gender"] else None,
                           total=total, large=large, kind="bar",
                           bar_format=bar_format, polypharmacy=(use_threshold or "time" in type))
            plot.plot_graph(data, img_path="../results/" + "_".join([type, metric_, variable, drug_class_file_name]))
            
        elif output == "graph":
            data = data.reset_index()
            #plot = Graph(metric, variable, language="EN", filters=filter, top_n=20)
            plot = Graph(metric, variable, language="EN", filters=filter)
            plot.plot_graph(data, img_path="../results/" + "_".join([type, metric_, variable, drug_class_file_name]))
            
        elif output == "csv":
            data = data.unstack(["year", "age_group"])
            #data_rel = (data * 100 / data.sum()).round(4)
            data = data.stack(["gender", "age_group"]).unstack(variable).fillna(0)#.round(4)
            #data_rel = data_rel.stack(["gender", "age_group"]).unstack(variable).fillna(0)
            data.to_csv("../results/" + "_".join([type, metric_, variable, drug_class_file_name]) + ".csv")
            #data_rel.to_csv("../results/" + "_".join([type, metric_, "rel", variable, drug_class_file_name]) + ".csv")
            
            #data_total = data.groupby(level=[variable, "year"]).sum()
            #data_total = data_total.unstack(["year"])
            #data_total_rel = (data_total * 100 / data_total.sum()).round(4)
            #data_total = data_total.stack(["gender"]).unstack(variable).fillna(0).round(4)
            #data_total_rel = data_total_rel.stack(["gender"]).unstack(variable).fillna(0)
            #data_total.to_csv("../results/" + "_".join([type, metric_, variable, drug_class_file_name]) + ".csv")
            #data_total_rel.to_csv("../results/" + "_".join([type, metric_, "a_rel", variable, drug_class_file_name]) + ".csv")


def get_time_polypharmacy_plot(type, metric, variable, min_year, max_year,
                          divide_by=None, stacked=True, total=False,
                          bar_format="{:.4f}", large=False, normalise=False, output="plot",
                          ascending=None, extra_variables=[]):
    
    year_filters = {"year": list(range(min_year, max_year + 1))}
    age_group_filters = {"age_group": non_minor_age_groups}
    gender_filters = {"gender": ["M", "F"]}

    if "same-class" in type:
        drug_classes = ["Antidepressivo", "Antipsicótico", "Benzodiazepina ou similar", "Estabilizador de humor"]
        drug_class_filters = [{"drug_class": class_} for class_ in drug_classes]
        filters = list({**x, **year_filters, **age_group_filters, **gender_filters} for x in drug_class_filters)
            
    else:
        #drug_classes = ["Antidepressivo", "Antipsicótico", "Benzodiazepina ou similar", "Estabilizador de humor"]
        #drug_class_filters = [{"drug_class": class_} for class_ in drug_classes]
        #filters = list({**x, **year_filters, **age_group_filters, **gender_filters} for x in drug_class_filters)
        filters = [{**year_filters, **age_group_filters, **gender_filters}]
        
    divide_by = convert_to_iterable(divide_by)
    normalise_by = ["year", "age_group", "gender", "district"] if normalise else []
    metric_ = "user_count" if "users" in metric else metric
    
    for filter in filters:
    
        if metric == "user_count":
            info = TimePolypharmacyUsersInfo(variable, type,
                                             filters={k: filter[k] for k in ["drug_class", "gender", "year"] if k in filter}, divide_by=divide_by)
        else:
            info = TimePolypharmacyInfo(metric, variable, type, filters=filter,
                                        divide_by=divide_by, ascending=ascending,
                                        normalise_by=convert_to_iterable(normalise_by),
                                        extra_variables=convert_to_iterable(extra_variables))

        data, _ = get_dataframe(info, metric, variable, min_year, max_year,
                                normalise_by, divide_by, bar_format,
                                filter, year_filters, age_group_filters,
                                extra_variables=extra_variables)
                
        drug_class_file_name = filter["drug_class"].replace("ó","o") if "drug_class" in filter else ""
        
        if min_year == max_year:
            drug_class_file_name += "_" + str(min_year)
            
        if output == "plot":
            plot = BarPlot(metric_, variable, filters=filter, stacked=stacked, 
                           plot_colours=gender_plot_colours if divide_by == ["gender"] else None,
                           total=total, large=large, kind="bar",
                           bar_format=bar_format, polypharmacy=True)
            plot.plot_graph(data, img_path="../results/" + "_".join(["time", type, metric_, variable, drug_class_file_name]))
            
        else:
            #data = data.stack("gender").groupby("year").sum()
            data.to_csv("../results/" + "_".join(["time", type, metric_, variable, drug_class_file_name]) + ".csv")


def get_all_prescription_trends_plots():

    get_prescription_trends_plot("sum_dispensed_dids", "year", 2016, 2022, normalise=True, divide_by="gender", regression=True, extra_variables=["age_group"], fix_missing_values=True)
    get_prescription_trends_plot("sum_dispensed_dids", "year", 2016, 2022, normalise=True, divide_by="gender", total=True, fix_missing_values=True)
    get_prescription_trends_plot("prescription_count", "year", 2016, 2022, divide_by="gender", bar_format="%d", total=True)
    get_prescription_trends_plot("sum_regular_price", "year", 2016, 2022, divide_by="gender", bar_format="{:.2f}", total=True, fix_missing_values=True)
    get_prescription_trends_plot("sum_copayment", "year", 2016, 2022, divide_by="gender", bar_format="{:.2f}", total=True, fix_missing_values=True)
    get_prescription_trends_plot("sum_dispensed_dids", "age_group", 2022, 2022, divide_by="gender", normalise=True, total=True)
    get_prescription_trends_plot("sum_dispensed_dids", "spec_group", 2022, 2022, divide_by="gender", normalise=True, total=True, ascending=False)
    get_prescription_trends_plot("users_drug_class", "year", 2016, 2022, divide_by="gender", bar_format="%d", total=True)
    
    #Big plots
    get_prescription_trends_plot("users_drug_name", "drug_name", 2019, 2022, divide_by="year", large=True, stacked=False)
    get_prescription_trends_plot("sum_dispensed_dids", "district", 2022, 2022, divide_by="gender", normalise=True, total=True, average=True, ascending=False, large=True)
    get_prescription_trends_plot("sum_dispensed_dids", "drug_name", 2022, 2022, divide_by="gender", normalise=True, total=True, ascending=False, large=True)
    
    
def get_all_prescription_polypharmacy_plots():
    
    for type in ("total", "same-class", "multi-class"):
        
        drug_or_class_variable = "prescribed_drug_classes" if type == "multi-class" else "prescribed_drugs"
        
        count_variable = "count_" + drug_or_class_variable
        max_count_variable = "max_" + count_variable
        
        get_prescription_polypharmacy_plot(type, "event_count", count_variable, 2020, 2022, divide_by="gender", extra_variables=["year", "age_group"], output="csv")
        get_prescription_polypharmacy_plot(type, "sum_dispensed_dids", count_variable, 2020, 2022, normalise=True, divide_by="gender", extra_variables=["year", "age_group"], output="csv")
        
        get_prescription_polypharmacy_plot(type, "event_count", count_variable, 2020, 2022, divide_by="year", stacked=False)
        
        get_prescription_polypharmacy_plot(type, "sum_dispensed_dids", count_variable, 2020, 2022, divide_by="year", normalise=True, bar_format="{:.2f}", stacked=False)
        get_prescription_polypharmacy_plot(type, "sum_regular_price", count_variable, 2020, 2022, divide_by="year", bar_format="{:.2f}", stacked=False)
        get_prescription_polypharmacy_plot(type, "sum_copayment", count_variable, 2020, 2022, divide_by="year", bar_format="{:.2f}", stacked=False)
        
        get_prescription_polypharmacy_plot(type, "sum_dispensed_dids", "age_group", 2022, 2022, divide_by="gender", normalise=True, total=True, use_threshold=True)
        get_prescription_polypharmacy_plot(type, "sum_dispensed_dids", "spec_group" , 2022, 2022, divide_by="gender", normalise=True, total=True, ascending=False, use_threshold=True)
        get_prescription_polypharmacy_plot(type, "sum_dispensed_dids", "district", 2022, 2022, divide_by="gender", normalise=True, total=True, large=True, ascending=False, use_threshold=True)
        
        get_prescription_polypharmacy_plot(type, "event_count", drug_or_class_variable, 2022, 2022, ascending=False, large=True, output="graph")
        
        get_prescription_polypharmacy_plot(type, "user_count", max_count_variable, 2020, 2022, divide_by="year", bar_format="%d", stacked=False)
    
    
def get_all_time_polypharmacy_plots():
    
    for type in ("total", "same-class", "multi-class"):
                
        get_time_polypharmacy_plot(type, "sum_dispensed_dids", "year", 2020, 2022, divide_by="gender", normalise=True, extra_variables=["age_group"], output="csv")
        
        get_time_polypharmacy_plot(type, "sum_dispensed_dids", "year", 2020, 2022, divide_by="gender", normalise=True, total=True)
        get_time_polypharmacy_plot(type, "sum_regular_price", "year", 2020, 2022, divide_by="gender", bar_format="{:.2f}", total=True)
        get_time_polypharmacy_plot(type, "sum_copayment", "year", 2020, 2022, divide_by="gender", bar_format="{:.2f}", total=True)
    
        get_time_polypharmacy_plot(type, "sum_dispensed_dids", "age_group", 2022, 2022, divide_by="gender", normalise=True, total=True)
        get_time_polypharmacy_plot(type, "sum_dispensed_dids", "spec_group" , 2022, 2022, divide_by="gender", normalise=True, total=True, ascending=False)
        get_time_polypharmacy_plot(type, "sum_dispensed_dids", "district", 2022, 2022, divide_by="gender", normalise=True, total=True, large=True, ascending=False)
    
        get_time_polypharmacy_plot(type, "user_count", "year", 2020, 2022, divide_by="gender", bar_format="%d", total=True)


if __name__ == "__main__":
    get_all_prescription_trends_plots()
    get_all_prescription_polypharmacy_plots()
    get_all_time_polypharmacy_plots()