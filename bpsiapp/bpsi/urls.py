from django.urls import path
from .views import prescriptions, polypharmacy, time_polypharmacy, demographics, dispensations, base_data

urlpatterns = [
    path("prescriptions", prescriptions.get_prescriptions_info),
    path("dispensations/basic", dispensations.get_dispensations_basic),
    path("dispensations/full", dispensations.get_dispensations_full),
    path("epe/add", dispensations.add_estimated_periods_of_exposure),
    path("epe/get", dispensations.get_estimated_periods_of_exposure),
    
    path("polypharmacy/same-class", polypharmacy.get_same_class_polypharmacy_info),
    path("polypharmacy/multi-class", polypharmacy.get_multi_class_polypharmacy_info),
    path("polypharmacy/total", polypharmacy.get_total_polypharmacy_info),
    
    path("time-polypharmacy/same-class/add", time_polypharmacy.add_time_same_class_polypharmacy_events),
    path("time-polypharmacy/multi-class/add", time_polypharmacy.add_time_multi_class_polypharmacy_events),
    path("time-polypharmacy/total/add", time_polypharmacy.add_time_total_polypharmacy_events),
    
    path("time-polypharmacy/same-class", time_polypharmacy.get_time_same_class_polypharmacy_info),
    path("time-polypharmacy/multi-class", time_polypharmacy.get_time_multi_class_polypharmacy_info),
    path("time-polypharmacy/total", time_polypharmacy.get_time_total_polypharmacy_info),
    
    path("users/prescriptions/by-drug-class", prescriptions.get_prescription_users_by_drug_class),
    path("users/prescriptions/by-drug-name", prescriptions.get_prescription_users_by_drug_name),
    
    path("users/polypharmacy/same-class", polypharmacy.get_same_class_polypharmacy_users),
    path("users/polypharmacy/multi-class", polypharmacy.get_multi_class_polypharmacy_users),
    path("users/polypharmacy/total", polypharmacy.get_total_polypharmacy_users),
    
    path("users/time-polypharmacy/same-class", time_polypharmacy.get_time_same_class_polypharmacy_users),
    path("users/time-polypharmacy/multi-class", time_polypharmacy.get_time_multi_class_polypharmacy_users),
    path("users/time-polypharmacy/total", time_polypharmacy.get_time_total_polypharmacy_users),
    
    path("top-combinations/polypharmacy/same-class", polypharmacy.get_top_same_class_polypharmacy_combinations),
    path("top-combinations/polypharmacy/multi-class", polypharmacy.get_top_multi_class_polypharmacy_combinations),
    path("top-combinations/polypharmacy/total", polypharmacy.get_top_total_polypharmacy_combinations),
    
    path("top-combinations/time-polypharmacy/same-class", time_polypharmacy.get_top_time_same_class_polypharmacy_combinations),
    path("top-combinations/time-polypharmacy/multi-class", time_polypharmacy.get_top_time_multi_class_polypharmacy_combinations),
    path("top-combinations/time-polypharmacy/total", time_polypharmacy.get_top_time_total_polypharmacy_combinations),
    
    path("demographics", demographics.get_demographics_info),
    
    path("drugs", base_data.get_drugs),
    path("med-specialties", base_data.get_medical_specialties),
    path("municipalities", base_data.get_municipalities)
]