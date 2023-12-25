from .utils import get_table_content
from bpsi.models import SameClassPolypharmacyView, MultiClassPolypharmacyView, TotalPolypharmacyView

possible_same_class_polypharmacy_variables = set(["year", "drug_type", "municipality", "district", "nuts3", "nuts2", "nuts1", "med_specialty", "spec_group", "spec_major", "age_group", "gender", "prescribed_drugs", "count_prescribed_drugs"])
possible_multi_class_polypharmacy_variables = set(["year", "municipality", "district", "nuts3", "nuts2", "nuts1", "med_specialty", "spec_group", "spec_major", "age_group", "gender", "prescribed_drug_types", "prescribed_drugs", "count_prescribed_drug_types"])
possible_total_polypharmacy_variables = set(["year", "municipality", "district", "nuts3", "nuts2", "nuts1", "med_specialty", "spec_group", "spec_major", "age_group", "gender", "prescribed_drugs", "count_prescribed_drugs"])
possible_polypharmacy_metrics = set(["count_presc_details"])

def get_same_class_polypharmacy_info(request):
    """Returns a list of dictionaries containing polypharmacy-related information.
    Possible variables: [year, drug_type, district, 
                         municipality (only when combined with district),
                         nuts3, nuts2, nuts1,
                         med_specialty, spec_group, spec_major,
                         age_group, gender, 
                         prescribed_drug_types, prescribed_drugs, count_prescribed_drug_types]
    Possible metrics: [count_presc_details]"""
    
    return get_table_content(request,
                             SameClassPolypharmacyView,
                             possible_same_class_polypharmacy_variables,
                             possible_polypharmacy_metrics,
                             aggregate=True)

def get_multi_class_polypharmacy_info(request):
    """Returns a list of dictionaries containing polypharmacy-related information.
    Possible variables: [year, district, 
                         municipality (only when combined with district),
                         nuts3, nuts2, nuts1,
                         med_specialty, spec_group, spec_major,
                         age_group, gender, 
                         prescribed_drug_types, prescribed_drugs, count_prescribed_drug_types]
    Possible metrics: [count_presc_details]"""
    
    return get_table_content(request,
                             MultiClassPolypharmacyView,
                             possible_multi_class_polypharmacy_variables,
                             possible_polypharmacy_metrics,
                             aggregate=True)

def get_total_polypharmacy_info(request):
    """Returns a list of dictionaries containing polypharmacy-related information.
    Possible variables: [year, district, 
                         municipality (only when combined with district),
                         nuts3, nuts2, nuts1,
                         med_specialty, spec_group, spec_major,
                         age_group, gender, 
                         prescribed_drugs, count_prescribed_drugs]
    Possible metrics: [count_presc_details]"""
    
    return get_table_content(request,
                             TotalPolypharmacyView,
                             possible_total_polypharmacy_variables,
                             possible_polypharmacy_metrics,
                             aggregate=True)