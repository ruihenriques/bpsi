from data import PrescriptionInfo, PopulationDemographicsInfo
import numpy as np
metric = "sum_prescribed_dids"
vars = ["age_group", "med_specialty"]
#vars = ["age_group", "year"]
normalise_by = ["year", "age_group", "district"]
divide_by = ["gender"]

if normalise_by is not None:
    assert "year" in normalise_by
    vars = list(set(vars + normalise_by))
    print(normalise_by)
    
data_info = PrescriptionInfo(metric, vars, filters={"drug_class": "Antidepressivo"}, divide_by=divide_by)
data = data_info.get_dataframe().set_index(vars + divide_by)
pop_data = PopulationDemographicsInfo(normalise_by, divide_by=divide_by).get_dataframe()

pop_data = pop_data.set_index(normalise_by + divide_by)
pop_data_by_district = pop_data.groupby(level=["district", "year"] + divide_by, axis=0).sum()
frac_pop_data_by_district_and_age_group = pop_data.div(pop_data_by_district)

# Get population distribution at the national level
# For each age group, divide its population by the total population
national_pop_data = pop_data_by_district.groupby(level=["year"] + divide_by, axis=0).sum()
national_pop_data_by_age_group = pop_data.groupby(level=["age_group", "year"] + divide_by, axis=0).sum()
frac_national_pop_data_by_age_group = national_pop_data_by_age_group.div(national_pop_data)

# This way, we can divide the national ratio by each district's age group ratio
# Values with unknown districts are not normalised (ratio = 1)
normalisation_ratio = frac_national_pop_data_by_age_group \
                        .div(frac_pop_data_by_district_and_age_group) \
                        .fillna(1)

normalisation_ratio.columns = data.columns
data = data.mul(normalisation_ratio).groupby(level=["age_group", "year"] + divide_by).sum()
print(data)