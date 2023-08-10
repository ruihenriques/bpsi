from django.core.management.base import BaseCommand
from .populate_demographics import populate_demographics
from .populate_med_specialties import populate_med_specialties
from .populate_drugs import populate_drugs
from .populate_prescriptions import populate_prescriptions
from .populate_contacts import populate_appointment_contacts, populate_primary_healthcare_contacts, populate_emergency_contacts, populate_hospitalisation_contacts

class Command(BaseCommand):
    def handle(self, *args, **options):
        min_year = 2016
        max_year = 2019
        #populate_demographics()
        #populate_med_specialties()
        #populate_drugs()
        locations_dict = {}
        locations_dict = populate_prescriptions(min_year, max_year, locations_dict=locations_dict)
        locations_dict = populate_appointment_contacts(min_year, max_year, locations_dict=locations_dict)
        locations_dict = populate_primary_healthcare_contacts(min_year, max_year, locations_dict=locations_dict)
        locations_dict = populate_emergency_contacts(min_year, max_year, locations_dict=locations_dict)
        locations_dict = populate_hospitalisation_contacts(min_year, max_year, locations_dict=locations_dict)