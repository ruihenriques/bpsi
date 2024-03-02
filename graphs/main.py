from data import PrescriptionInfo, PrescriptionInfoConsumptionRatio, PopulationDemographicsInfo, UsersInfoByDrugClass, UsersInfoByDrugName
from plot import BarPlot
from calendar import isleap
from mappings import gender_plot_colours
                
drug_classes = ["Antidepressivo", "Antipsicótico", "Benzodiazepina"]
non_minor_age_groups = ["18-29", "30-39", "40-49", "50-59", "60-69", "70-79", "80+"]

def get_prescription_plot(metric, variable, min_year, max_year, normalise_by=None, divide_by=None, bar_format="{:.3f}", total=False):
    drug_class_filters = [{"drug_class": class_, "age_group": non_minor_age_groups} for class_ in drug_classes]
    year_filters = [{"year": list(range(min_year, max_year+1))}]
    filters = list({**x, **y} for x in drug_class_filters for y in year_filters)
    
    for filter in filters:
        
        if normalise_by:
            df_vars = list(set([variable] + normalise_by))
        else:
            df_vars = variable
        
        if metric == "consumption_ratio":
            info = PrescriptionInfoConsumptionRatio(df_vars, filters=filter, divide_by=divide_by)
        else:
            info = PrescriptionInfo(metric, df_vars, filters=filter, divide_by=divide_by)
        data = info.get_dataframe(info.get_data())
        
        is_metric_dids = metric in ["sum_dispensed_dids", "sum_prescribed_dids"]
        
        if normalise_by or is_metric_dids:
            pop_info = PopulationDemographicsInfo(df_vars, filters=year_filters[0], divide_by=divide_by)
            pop_data = pop_info.get_dataframe(pop_info.get_data())
            
        if normalise_by:
            
            # Get population distribution by district
            sum_pop_data_by_district = pop_data.groupby(level=[0, 1], axis=0).sum()
            frac_pop_data_by_district = pop_data.div(sum_pop_data_by_district)
            
            # Get population distribution at the national level
            # TODO: Change level attribute to names instead of ints
            sum_pop_data = pop_data.groupby(level=0, axis=0).sum()
            sum_pop_data_national_by_age_group = pop_data.groupby(level=[0, 2], axis=0).sum()
            frac_pop_data_national_by_age_group = sum_pop_data_national_by_age_group.div(sum_pop_data)
            
            # Values with unknown districts are not normalised (ratio = 1)
            normalisation_ratio = frac_pop_data_by_district.div(frac_pop_data_national_by_age_group) \
                                                           .fillna(1)
                                                           
            # TODO: Reshape the dataframes properly to preserve the original metrics after the normalisation
            data = data.mul(normalisation_ratio).groupby(level=variable).sum()
            
        if is_metric_dids:
            pop_data = pop_data.groupby(level=variable).sum().sum(axis=1).to_frame()
            pop_data.columns = ["population"]
            
            pop_data["days_in_year"] = pop_data.index.map(lambda year: 365 + isleap(year))
            
            data.drop(columns="I", inplace=True, errors="ignore")
            # Divide by population
            data = (data * 1000).div(pop_data["population"] * pop_data["days_in_year"], axis="index")
            
        plot = BarPlot(metric, variable, filters=filter, stacked=True, plot_colours=gender_plot_colours, total=total, bar_format=bar_format)
        plot.plot_graph(data, img_path="../results/" + metric + "_" + variable + "_" + filter["drug_class"])
        
def get_users_plot(variable, divide_by=None):
    
    if variable == "drug_class":
        class_ = UsersInfoByDrugClass
        filters = [{"drug_class": drug_classes}]
    else:
        class_ = UsersInfoByDrugName
        filters = [{"drug_class": class_} for class_ in drug_classes]
    for filter in filters:
        info = class_(variable, divide_by=divide_by, filters=filter)
        data = info.get_dataframe(info.get_data())
        plot_filter = filter if len(filters) > 1 else None
        plot = BarPlot("user_count", variable, filters=plot_filter)
        path = "../results/" + "user_count" + "_" + variable
        if plot_filter is not None:
            path += "_" + filter["drug_class"]
        plot.plot_graph(data, img_path=path)
        

if __name__ == "__main__":
    #get_prescription_plot("sum_prescribed_dids", "year", 2016, 2022, normalise_by=["district", "age_group"], divide_by="gender", total=True)
    #get_prescription_plot("sum_dispensed_dids", "year", 2016, 2022, normalise_by=["district", "age_group"], divide_by="gender", total=True)
    #get_prescription_plot("sum_prescribed_dids", "age_group", 2016, 2022, normalise_by=["district", "age_group"], divide_by="year")
    #get_prescription_plot("sum_dispensed_dids", "age_group", 2016, 2022, normalise_by=["district", "age_group"], divide_by="year")
    #get_prescription_plot("prescription_count", "year", 2016, 2022, divide_by="gender", bar_format="%d", total=True)
    #get_prescription_plot("consumption_ratio", "year", 2016, 2022, total=True)
    #get_prescription_plot("sum_regular_price", "year", 2016, 2022, divide_by="gender", bar_format="{:.2f}", total=True)
    #get_prescription_plot("sum_copayment", "year", 2016, 2022, divide_by="gender", bar_format="{:.2f}", total=True)
    get_users_plot("drug_class", "year")
    #get_users_plot("drug_name", "year")