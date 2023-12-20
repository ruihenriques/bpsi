from data import PrescriptionInfo, PrescriptionInfoConsumptionRatio, UsersInfoByDrugName, UsersInfoByDrugType, PolypharmacyInfo, PopulationDemographicsInfo
from plot import BarPlot
from calendar import isleap
                
def get_prescription_plot(metric, variable, min_year, max_year):
    drug_type_filters = [{"drug_type": type} for type in ["Antidepressivo", "Antipsicótico", "Ansiolítico"]]
    year_filters = [{"year": list(range(min_year, max_year+1))}]
    filters = list({**x, **y} for x in drug_type_filters for y in year_filters)
    
    for filter in filters:
        print(filter, year_filters)
        if metric == "consumption_ratio":
            info = PrescriptionInfoConsumptionRatio(variable, filters=filter)
        else:
            info = PrescriptionInfo(metric, variable, filters=filter)
        data = info.get_dataframe(info.get_data())
            
        if metric in ["sum_dispensed_dids", "sum_prescribed_dids"]:
            info = PopulationDemographicsInfo(variable, filters=year_filters[0])
            pop_data = info.get_dataframe(info.get_data())
            pop_data["days_in_year"] = pop_data.index
            for year in pop_data["days_in_year"]:
                pop_data["days_in_year"][year] = 365 + isleap(year)
            # Divide by population
            data[metric] = (data[metric] * 1000) / (pop_data["population"] * pop_data["days_in_year"])
            
        plot = BarPlot(metric, variable, filters=filter)
        plot.plot_graph(data)

if __name__ == "__main__":
    #get_plot("presc_details", "count_presc_details", ascending=False)
    get_prescription_plot("sum_dispensed_dids", "year", 2016, 2022)