from data import PrescriptionInfo, PrescriptionInfoConsumptionRatio, UsersInfoByDrugName, UsersInfoByDrugType, PolypharmacyInfo, PopulationDemographicsInfo
from plot import BarPlot
                
def get_prescription_plot(metric, variable, min_year, max_year):
    drug_type_filters = [{"drug_type": type} for type in ["Antidepressivo", "Antipsicótico", "Ansiolítico"]]
    year_filters = [{"year": list(range(min_year, max_year+1))}]
    filters = list({**x, **y} for x in drug_type_filters for y in year_filters)
    
    for filter in filters:
        if metric == "consumption_ratio":
            data = PrescriptionInfoConsumptionRatio(variable, filters=filter).get_dataframe()
        else:
            data = PrescriptionInfo(metric, variable, filters=filter).get_dataframe()
            
        if metric in ["sum_dispensed_dids", "sum_prescribed_dids"]:
            pop_data = PopulationDemographicsInfo(variable, filters=filter).get_dataframe()
            # Divide by population
            data[metric] /= pop_data["population"]
            
        plot = BarPlot(metric, variable, filters=filter)
        plot.plot_graph(data)

if __name__ == "__main__":
    #get_plot("presc_details", "count_presc_details", ascending=False)
    get_prescription_plot("year", "prescription_count", 2016, 2022)