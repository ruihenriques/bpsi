from bpsi.models import TimeTotalPolypharmacyDispensation, TimeSameClassPolypharmacyDispensation, TimeMultiClassPolypharmacyDispensation, \
    TimeSameClassPolypharmacyView, TimeMultiClassPolypharmacyView, TimeTotalPolypharmacyView, \
    TimeSameClassPolypharmacyUsersView, TimeMultiClassPolypharmacyUsersView, TimeTotalPolypharmacyUsersView, \
    TimeSameClassPolypharmacyDispensationsView, TimeMultiClassPolypharmacyDispensationsView, TimeTotalPolypharmacyDispensationsView
from django.http import JsonResponse, HttpResponse
from django.db.models import Max
from .utils import request_has_body, get_table_content, get_polypharmacy_combinations
import json

possible_time_same_class_polypharmacy_variables = {"year", "age_group", "gender", "municipality", "district", "drug_class", "dispensed_drugs", "count_dispensed_drugs", "med_specialties", "spec_groups", "spec_majors"}
possible_time_multi_class_polypharmacy_variables = {"year", "age_group", "gender", "municipality", "district", "dispensed_drug_classes", "count_dispensed_drug_classes", "med_specialties", "spec_groups", "spec_majors"}
possible_time_total_polypharmacy_variables = {"year", "age_group", "gender", "municipality", "district", "dispensed_drugs", "count_dispensed_drugs", "med_specialties", "spec_groups", "spec_majors"}
possible_time_polypharmacy_metrics = {"event_count"}

possible_time_same_class_polypharmacy_dispensations_variables = {"year", "drug_name", "drug_subclass", "drug_class", "age_group", "gender", "municipality", "district", "med_specialty", "spec_group", "spec_major", "disp_occurences"}
possible_time_multi_class_polypharmacy_dispensations_variables = {"year", "drug_name", "drug_subclass", "drug_class", "age_group", "gender", "municipality", "district", "med_specialty", "spec_group", "spec_major", "disp_occurences"}
possible_time_total_polypharmacy_dispensations_variables = {"year", "drug_name", "drug_subclass", "drug_class", "age_group", "gender", "municipality", "district", "med_specialty", "spec_group", "spec_major", "disp_occurences"}
possible_time_polypharmacy_dispensations_metrics = {"sum_dispensed_ddds", "sum_regular_price", "sum_copayment"}

possible_time_same_class_polypharmacy_users_variables = {"year", "gender", "drug_class", "max_count_dispensed_drugs"}
possible_time_multi_class_polypharmacy_users_variables = {"year", "gender", "max_count_dispensed_drug_classes"}
possible_time_total_polypharmacy_users_variables = {"year", "gender", "max_count_dispensed_drugs"}
possible_time_polypharmacy_users_metrics = {"user_count"}

def add_polypharmacy_events(request, table, drug_class=False):
    
    if not request_has_body(request):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "data" not in data:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    events = []
    
    if drug_class:
        for (drug_class, disps) in data["data"]:
            for disp in disps:
                events.append(table(drug_class=drug_class, dispensation_id=disp))
            
    else:
        for disp in data["data"]:
            events.append(table(dispensation_id=disp))
            
    table.objects.bulk_create(events)
    
    return HttpResponse()

def add_time_total_polypharmacy_events(request):
    
    return add_polypharmacy_events(request, TimeTotalPolypharmacyDispensation)

def add_time_same_class_polypharmacy_events(request):
    
    return add_polypharmacy_events(request, TimeSameClassPolypharmacyDispensation, drug_class=True)
    
def add_time_multi_class_polypharmacy_events(request):
    
    return add_polypharmacy_events(request, TimeMultiClassPolypharmacyDispensation)

def get_time_same_class_polypharmacy_info(request):
    
    return get_table_content(request,
                             TimeSameClassPolypharmacyDispensationsView,
                             possible_time_same_class_polypharmacy_dispensations_variables,
                             possible_time_polypharmacy_dispensations_metrics,
                             aggregate=True)

def get_time_multi_class_polypharmacy_info(request):

    return get_table_content(request,
                             TimeMultiClassPolypharmacyDispensationsView,
                             possible_time_multi_class_polypharmacy_dispensations_variables,
                             possible_time_polypharmacy_dispensations_metrics,
                             aggregate=True)

def get_time_total_polypharmacy_info(request):
    
    return get_table_content(request,
                             TimeTotalPolypharmacyDispensationsView,
                             possible_time_total_polypharmacy_dispensations_variables,
                             possible_time_polypharmacy_dispensations_metrics,
                             aggregate=True)

def get_time_same_class_polypharmacy_users(request):
    """
    Possible variables: [year, gender, drug_class, max_count_dispensed_drugs]
    Possible metrics: [user_count]"""
                       
    return get_table_content(request,
                             TimeSameClassPolypharmacyUsersView,
                             possible_time_same_class_polypharmacy_users_variables,
                             possible_time_polypharmacy_users_metrics)

def get_time_multi_class_polypharmacy_users(request):
    """
    Possible variables: [year, gender, drug_class, max_count_dispensed_drug_classes]
    Possible metrics: [user_count]"""
    
    return get_table_content(request,
                             TimeMultiClassPolypharmacyUsersView,
                             possible_time_multi_class_polypharmacy_users_variables,
                             possible_time_polypharmacy_users_metrics)
    
def get_time_total_polypharmacy_users(request):
    """
    Possible variables: [year, gender, max_count_dispensed_drugs]
    Possible metrics: [user_count]"""
                       
    return get_table_content(request,
                             TimeTotalPolypharmacyUsersView,
                             possible_time_total_polypharmacy_users_variables,
                             possible_time_polypharmacy_users_metrics)