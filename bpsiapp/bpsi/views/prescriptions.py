from bpsi.models import PrescriptionMetricsView, PrescriptionUsersByDrugClassView, PrescriptionUsersByDrugNameView
from .utils import get_table_content

possible_prescription_variables = {"year", "drug_name", "drug_class", "district", "municipality", "nuts3", "nuts2", "nuts1", "med_specialty", "spec_group", "spec_major", "age_group", "gender"}
possible_user_drug_class_variables = {"year", "drug_class", "gender"}
possible_user_drug_name_variables = {"year", "drug_name", "gender"}

possible_prescription_metrics = {"population", "sum_prescribed_qty", "sum_dispensed_qty", "sum_prescribed_ddds", "sum_dispensed_ddds", "sum_regular_price", "sum_copayment", "prescription_count"}
possible_user_metrics = {"user_count"}

def get_prescriptions_info(request):
    """Returns a list of dictionaries containing the information about the prescriptions.
    Possible variables: [year, drug_name, drug_class, district, 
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

def get_prescription_users_by_drug_class(request):
    """Returns a list of dictionaries containing the information about the users.
    Possible variables: [year, gender, drug_class]
    Possible metrics: [user_count]"""
                       
    return get_table_content(request,
                             PrescriptionUsersByDrugClassView,
                             possible_user_drug_class_variables,
                             possible_user_metrics,
                             aggregate=True)

def get_prescription_users_by_drug_name(request):
    """Returns a list of dictionaries containing the information about the users.
    Possible variables: [year, gender, drug_name]
    Possible metrics: [user_count]
    Additional possible filters: [drug_class]"""
    
    return get_table_content(request,
                             PrescriptionUsersByDrugNameView,
                             possible_user_drug_name_variables,
                             possible_user_metrics,
                             additional_possible_filters={"drug_class"},
                             aggregate=True)