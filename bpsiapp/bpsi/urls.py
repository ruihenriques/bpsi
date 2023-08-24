from django.urls import path
from .views import prescriptions

urlpatterns = [
    path('prescriptions', prescriptions.get_prescriptions_info),
]