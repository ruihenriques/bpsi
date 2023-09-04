from django.urls import path
from .views import prescriptions

urlpatterns = [
    path("prescriptions", prescriptions.get_prescriptions_info),
    path("users", prescriptions.get_prescription_users_info),
    path("users/overall", prescriptions.get_prescription_users_general_info),
]