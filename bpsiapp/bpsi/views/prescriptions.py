from bpsi.models import PrescriptionMetricsView, PrescriptionUsersByDrugTypeView, PrescriptionUsersByDrugNameView
from .utils import get_table_content

possible_prescription_variables = set(["year", "drug_name", "drug_type", "district", "municipality", "nuts3", "nuts2", "nuts1", "med_specialty", "spec_group", "spec_major", "age_group", "gender"])
possible_user_drug_type_variables = set(["year", "drug_type", "gender"])
possible_user_drug_name_variables = set(["year", "drug_name", "gender"])

possible_prescription_metrics = set(["population", "sum_prescribed_qty", "sum_dispensed_qty", "sum_prescribed_ddds", "sum_dispensed_ddds", "sum_regular_price", "sum_copayment", "prescription_count"])
possible_user_metrics = set(["user_count"])

def get_prescriptions_info(request):
    """Returns a list of dictionaries containing the information about the prescriptions.
    Possible variables: [year, drug_name, drug_type, district, 
                         municipality (only when combined with district),
                         nuts3, nuts2, nuts1,
                         med_specialty, spec_group, spec_major,
                         age_group, gender]
    Possible metrics: [sum_prescribed_qty, sum_dispensed_qty, 
                       sum_prescribed_ddds, sum_dispensed_ddds, sum_regular_price,
                       sum_copayment, prescription_count]"""
    
    return get_table_content(request,
                             PrescriptionMetricsView,
                             possible_prescription_variables,
                             possible_prescription_metrics,
                             aggregate=True)

def get_prescription_users_by_drug_type(request):
    """Returns a list of dictionaries containing the information about the users.
    Possible variables: [year, gender, drug_type]
    Possible metrics: [user_count]"""
                       
    return get_table_content(request,
                             PrescriptionUsersByDrugTypeView,
                             possible_user_drug_type_variables,
                             possible_user_metrics)

def get_prescription_users_by_drug_name(request):
    """Returns a list of dictionaries containing the information about the users.
    Possible variables: [year, gender, drug_name]
    Possible metrics: [user_count]
    Additional possible filters: [drug_type]"""
    
    return get_table_content(request,
                             PrescriptionUsersByDrugNameView,
                             possible_user_drug_name_variables,
                             possible_user_metrics,
                             possible_filters=possible_user_drug_name_variables
                                              .union(possible_user_metrics)
                                              .union(set(["drug_type"])))