from django.core.management.base import BaseCommand
from .populate_demographics import *
from .populate_med_specialties import *
from .populate_drugs import *
from .populate_prescriptions import *
from .populate_contacts import *

class Command(BaseCommand):
    def handle(self, *args, **options):
        min_year = 2019
        max_year = 2019
        municipalities, municipalities_key_dict = populate_demographics(min_year, max_year)
        #populate_med_specialties()
        #populate_drugs()
        #get_missing_drugs_and_boxes(min_year, max_year)
        locations_dict = set()
        #municipalities_key_dict = {}
        locations_dict = populate_prescriptions(min_year, max_year, locations_dict, municipalities, municipalities_key_dict)
        #max_year = 2019
        #locations_dict = populate_appointment_contacts(min_year, max_year, locations_dict, municipalities_key_dict)
        #locations_dict = populate_primary_healthcare_contacts(min_year, max_year, locations_dict, municipalities_key_dict)
        #locations_dict = populate_emergency_contacts(min_year, max_year, locations_dict, municipalities_key_dict)
        #locations_dict = populate_hospitalisation_contacts(min_year, max_year, locations_dict, municipalities_key_dict)