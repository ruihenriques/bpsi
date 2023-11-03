from django.urls import path
from .views import prescriptions, polypharmacy

urlpatterns = [
    path("prescriptions", prescriptions.get_prescriptions_info),
    path("users/by-drug-type", prescriptions.get_prescription_users_by_drug_type),
    path("users/by-drug-name", prescriptions.get_prescription_users_by_drug_name),
    path("polypharmacy", polypharmacy.get_polypharmacy_info)
]