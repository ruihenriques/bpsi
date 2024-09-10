from bpsi.models import TimeTotalPolypharmacyEvent, TimeSameClassPolypharmacyEvent, TimeMultiClassPolypharmacyEvent, \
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

def add_polypharmacy_events(request, table, param_names):
    
    if not request_has_body(request):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "data" not in data:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    events = []
    
    event_id = table.objects.aggregate(Max("event_id")).get("event_id__max")
    if event_id is None:
        event_id = -1
    
    for event in data["data"]:
        
        event_id += 1
        
        event, disps = event[:-1], event[-1]
        params_dict = {"event_id": event_id}
        
        for param_name, event_param in zip(param_names, event, strict=True):
            params_dict[param_name] = event_param
            
        for disp_id in disps:
            params_dict["dispensation_id"] = disp_id
            events.append(table(**params_dict))
            
    table.objects.bulk_create(events)
    
    return HttpResponse()

def add_time_total_polypharmacy_events(request):
    
    return add_polypharmacy_events(request, TimeTotalPolypharmacyEvent,
                                   ["year", "gender", "age_group", "municipality", "district", "prescription_count"])

def add_time_same_class_polypharmacy_events(request):
    
    return add_polypharmacy_events(request, TimeSameClassPolypharmacyEvent,
                                   ["drug_class", "year", "gender", "age_group", "municipality", "district", "prescription_count"])
    
def add_time_multi_class_polypharmacy_events(request):
    
    return add_polypharmacy_events(request, TimeMultiClassPolypharmacyEvent,
                                   ["year", "gender", "age_group", "municipality", "district", "prescription_count"])

def get_time_same_class_polypharmacy_info(request):
    
    if not request_has_body(request):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "metrics" not in data:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
        
    metric = data["metrics"][0]
    
    if metric == "event_count":
        table = TimeSameClassPolypharmacyView
        possible_variables = possible_time_same_class_polypharmacy_variables
        possible_metrics = possible_time_polypharmacy_metrics
    else:
        table = TimeSameClassPolypharmacyDispensationsView
        possible_variables = possible_time_same_class_polypharmacy_dispensations_variables
        possible_metrics = possible_time_polypharmacy_dispensations_metrics
        
    
    return get_table_content(request,
                             table,
                             possible_variables,
                             possible_metrics,
                             aggregate=True)

def get_time_multi_class_polypharmacy_info(request):
    
    if not request_has_body(request):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "metrics" not in data:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
        
    metric = data["metrics"][0]
    
    if metric == "event_count":
        table = TimeMultiClassPolypharmacyView
        possible_variables = possible_time_multi_class_polypharmacy_variables
        possible_metrics = possible_time_polypharmacy_metrics
    else:
        table = TimeMultiClassPolypharmacyDispensationsView
        possible_variables = possible_time_multi_class_polypharmacy_dispensations_variables
        possible_metrics = possible_time_polypharmacy_dispensations_metrics
    
    return get_table_content(request,
                             table,
                             possible_variables,
                             possible_metrics,
                             aggregate=True)

def get_time_total_polypharmacy_info(request):
    
    if not request_has_body(request):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "metrics" not in data:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
        
    metric = data["metrics"][0]
    
    if metric == "event_count":
        table = TimeTotalPolypharmacyView
        possible_variables = possible_time_total_polypharmacy_variables
        possible_metrics = possible_time_polypharmacy_metrics
    else:
        table = TimeTotalPolypharmacyDispensationsView
        possible_variables = possible_time_total_polypharmacy_dispensations_variables
        possible_metrics = possible_time_polypharmacy_dispensations_metrics
    
    return get_table_content(request,
                             table,
                             possible_variables,
                             possible_metrics,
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
    
def get_time_same_class_polypharmacy_combinations(request):
    return get_polypharmacy_combinations(request,
                                         TimeSameClassPolypharmacyView,
                                         "dispensed_drugs",
                                         {"year", "age_group", "gender", "drug_class"})
    
def get_time_multi_class_polypharmacy_combinations(request):
    return get_polypharmacy_combinations(request,
                                         TimeMultiClassPolypharmacyView,
                                         "dispensed_drug_classes",
                                         {"year", "age_group", "gender"})

def get_time_total_polypharmacy_combinations(request):
    return get_polypharmacy_combinations(request,
                                         TimeTotalPolypharmacyView,
                                         "dispensed_drugs",
                                         {"year", "age_group", "gender"})