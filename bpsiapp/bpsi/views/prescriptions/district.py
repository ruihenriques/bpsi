from .utils import get_prescriptions_info

def get_number_of_patients_by_district():
    return get_prescriptions_info(columns=["district"], group_by=["user_count"])

def get_number_of_prescriptions_by_district():
    return get_prescriptions_info(columns=["district"], group_by=["prescription_count"])

def get_number_of_prescribed_boxes_by_district():
    return get_prescriptions_info(columns=["district"], group_by=["sum_prescribed_qty"])

def get_number_of_dispensed_boxes_by_district():
    return get_prescriptions_info(columns=["district"], group_by=["sum_dispensed_qty"])

def get_number_of_prescribed_ddds_by_district():
    return get_prescriptions_info(columns=["district"], group_by=["sum_prescribed_ddds"])

def get_number_of_dispensed_ddds_by_district():
    return get_prescriptions_info(columns=["district"], group_by=["sum_dispensed_ddds"])

def get_total_cost_by_district():
    return get_prescriptions_info(columns=["district"], group_by=["sum_regular_price"])

def get_total_copayment_by_district():
    return get_prescriptions_info(columns=["district"], group_by=["sum_copayment"])