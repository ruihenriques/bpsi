from data import PrescriptionInfo, PrescriptionInfoConsumptionRatio, PopulationDemographicsInfo
from plot import BarPlot
from calendar import isleap
                
def get_prescription_plot(metric, variable, min_year, max_year, normalise_by=None, divide_by=None):
    drug_type_filters = [{"drug_type": type} for type in ["Antidepressivo", "Antipsicótico", "Ansiolítico"]]
    year_filters = [{"year": list(range(min_year, max_year+1))}]
    filters = list({**x, **y} for x in drug_type_filters for y in year_filters)
    
    for filter in filters:
        
        if normalise_by:
            df_vars = [variable] + normalise_by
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
            sum_pop_data = pop_data.groupby(level=0, axis=0).sum()
            sum_pop_data_national_by_age_group = pop_data.groupby(level=[0, 2], axis=0).sum()
            frac_pop_data_national_by_age_group = sum_pop_data_national_by_age_group.div(sum_pop_data)
            
            # Values with unknown districts are not normalised (ratio = 1)
            normalisation_ratio = frac_pop_data_by_district.div(frac_pop_data_national_by_age_group) \
                                                           .fillna(1)

            data = data.mul(normalisation_ratio).groupby(level=variable).sum()
            
        if is_metric_dids:
            pop_data = pop_data.groupby(level=variable).sum().sum(axis=1).to_frame()
            pop_data.columns = ["population"]
            
            pop_data["days_in_year"] = pop_data.index.map(lambda year: 365 + isleap(year))
            
            # Divide by population
            data = (data * 1000).div(pop_data["population"] * pop_data["days_in_year"], axis="index")
            print(data)
            
        plot = BarPlot(metric, variable, filters=filter, stacked=True)
        plot.plot_graph(data)

if __name__ == "__main__":
    get_prescription_plot("sum_prescribed_dids", "year", 2016, 2022, normalise_by=["district", "age_group"], divide_by="gender")
    #get_prescription_plot("prescription_count", "year", 2016, 2022)