from .utils import get_prescriptions_info

def get_number_of_patients_by_drug_type():
    return get_prescriptions_info(columns=["drug_type"], group_by=["user_count"])

def get_number_of_prescriptions_by_drug_type():
    return get_prescriptions_info(columns=["drug_type"], group_by=["prescription_count"])

def get_number_of_prescribed_boxes_by_drug_type():
    return get_prescriptions_info(columns=["drug_type"], group_by=["sum_prescribed_qty"])

def get_number_of_dispensed_boxes_by_drug_type():
    return get_prescriptions_info(columns=["drug_type"], group_by=["sum_dispensed_qty"])

def get_number_of_prescribed_ddds_by_drug_type():
    return get_prescriptions_info(columns=["drug_type"], group_by=["sum_prescribed_ddds"])

def get_number_of_dispensed_ddds_by_drug_type():
    return get_prescriptions_info(columns=["drug_type"], group_by=["sum_dispensed_ddds"])

def get_total_cost_by_drug_type():
    return get_prescriptions_info(columns=["drug_type"], group_by=["sum_regular_price"])

def get_total_copayment_by_drug_type():
    return get_prescriptions_info(columns=["drug_type"], group_by=["sum_copayment"])