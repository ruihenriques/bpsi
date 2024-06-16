from .utils import get_table_content, get_top_polypharmacy_combinations
from bpsi.models import SameClassPolypharmacyView, MultiClassPolypharmacyView, TotalPolypharmacyView, \
    SameClassPolypharmacyUsersView, MultiClassPolypharmacyUsersView, TotalPolypharmacyUsersView

possible_same_class_polypharmacy_variables = {"year", "drug_class", "municipality", "district", "nuts3", "nuts2", "nuts1", "med_specialty", "spec_group", "spec_major", "age_group", "gender", "prescribed_drugs", "count_prescribed_drugs"}
possible_multi_class_polypharmacy_variables = {"year", "municipality", "district", "nuts3", "nuts2", "nuts1", "med_specialty", "spec_group", "spec_major", "age_group", "gender", "prescribed_drug_classes", "prescribed_drugs", "count_prescribed_drug_classes"}
possible_total_polypharmacy_variables = {"year", "municipality", "district", "nuts3", "nuts2", "nuts1", "med_specialty", "spec_group", "spec_major", "age_group", "gender", "prescribed_drugs", "count_prescribed_drugs"}
possible_polypharmacy_metrics = {"sum_prescribed_ddds", "sum_dispensed_ddds", "sum_regular_price", "sum_copayment", "event_count"}

possible_same_class_polypharmacy_users_variables = {"year", "gender", "drug_class", "max_count_prescribed_drugs"}
possible_multi_class_polypharmacy_users_variables = {"year", "gender", "max_count_prescribed_drug_classes"}
possible_total_polypharmacy_users_variables = {"year", "gender", "max_count_prescribed_drugs"}
possible_polypharmacy_users_metrics = {"user_count"}

def get_same_class_polypharmacy_info(request):
    """Returns a list of dictionaries containing polypharmacy-related information.
    Possible variables: [year, drug_class, district, 
                         municipality (only when combined with district),
                         nuts3, nuts2, nuts1,
                         med_specialty, spec_group, spec_major,
                         age_group, gender, 
                         prescribed_drug_classes, prescribed_drugs, count_prescribed_drug_classes]
    Possible metrics: [event_count]"""
    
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
                         prescribed_drug_classes, prescribed_drugs, count_prescribed_drug_classes]
    Possible metrics: [event_count]"""
    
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
    Possible metrics: [event_count]"""
    
    return get_table_content(request,
                             TotalPolypharmacyView,
                             possible_total_polypharmacy_variables,
                             possible_polypharmacy_metrics,
                             aggregate=True)
    
def get_same_class_polypharmacy_users(request):
    """
    Possible variables: [year, gender, drug_class, max_count_prescribed_drugs]
    Possible metrics: [user_count]"""
                       
    return get_table_content(request,
                             SameClassPolypharmacyUsersView,
                             possible_same_class_polypharmacy_users_variables,
                             possible_polypharmacy_users_metrics)

def get_multi_class_polypharmacy_users(request):
    """
    Possible variables: [year, gender, drug_class, max_count_prescribed_drug_classes]
    Possible metrics: [user_count]"""
    
    return get_table_content(request,
                             MultiClassPolypharmacyUsersView,
                             possible_multi_class_polypharmacy_users_variables,
                             possible_polypharmacy_users_metrics)
    
def get_total_polypharmacy_users(request):
    """
    Possible variables: [year, gender, max_count_prescribed_drugs]
    Possible metrics: [user_count]"""
                       
    return get_table_content(request,
                             TotalPolypharmacyUsersView,
                             possible_total_polypharmacy_users_variables,
                             possible_polypharmacy_users_metrics)  

def get_top_same_class_polypharmacy_combinations(request):
    return get_top_polypharmacy_combinations(request,
                                             SameClassPolypharmacyView,
                                             "prescribed_drugs",
                                             {"year", "age_group", "gender", "drug_class"})
    
def get_top_multi_class_polypharmacy_combinations(request):
    return get_top_polypharmacy_combinations(request,
                                             MultiClassPolypharmacyView,
                                             "prescribed_drug_classes",
                                             {"year", "age_group", "gender"})

def get_top_total_polypharmacy_combinations(request):
    return get_top_polypharmacy_combinations(request,
                                             TotalPolypharmacyView,
                                             "prescribed_drugs",
                                             {"year", "age_group", "gender"})