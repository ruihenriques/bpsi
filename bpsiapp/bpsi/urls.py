from django.urls import path
from .views import prescriptions, polypharmacy, demographics, dispensations

urlpatterns = [
    path("prescriptions", prescriptions.get_prescriptions_info),
    path("dispensations", dispensations.get_dispensation_statistics),
    
    path("polypharmacy/same-class", polypharmacy.get_same_class_polypharmacy_info),
    path("polypharmacy/multi-class", polypharmacy.get_multi_class_polypharmacy_info),
    path("polypharmacy/total", polypharmacy.get_total_polypharmacy_info),
    
    path("users/prescriptions/by-drug-type", prescriptions.get_prescription_users_by_drug_type),
    path("users/prescriptions/by-drug-name", prescriptions.get_prescription_users_by_drug_name),
    
    path("users/polypharmacy/same-class", polypharmacy.get_same_class_polypharmacy_users),
    path("users/polypharmacy/multi-class", polypharmacy.get_multi_class_polypharmacy_users),
    path("users/polypharmacy/total", polypharmacy.get_total_polypharmacy_users),
    
    path("demographics", demographics.get_demographics_info),
    
]