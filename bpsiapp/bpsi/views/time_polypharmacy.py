from bpsi.models import TimeTotalPolypharmacyDispensation, TimeSameClassPolypharmacyDispensation, TimeMultiClassPolypharmacyDispensation, \
    TimeSameClassPolypharmacyView, TimeMultiClassPolypharmacyView, TimeTotalPolypharmacyView, \
    TimeSameClassPolypharmacyUsersView, TimeMultiClassPolypharmacyUsersView, TimeTotalPolypharmacyUsersView
from django.http import JsonResponse, HttpResponse
from .utils import request_has_body, get_table_content
import json

possible_time_polypharmacy_variables = {"year", "drug_name", "drug_subclass", "drug_class", "age_group", "gender", "municipality", "district", "med_specialty", "spec_group", "spec_major", "disp_occurences"}
possible_time_polypharmacy_metrics = {"sum_dispensed_ddds", "sum_regular_price", "sum_copayment"}

possible_time_same_class_polypharmacy_users_variables = {"year", "gender", "drug_class"}
possible_time_multi_class_polypharmacy_users_variables = {"year", "gender"}
possible_time_total_polypharmacy_users_variables = possible_time_multi_class_polypharmacy_users_variables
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
            
    table.objects.bulk_create([table(dispensation_id=disp) for disp in data["data"]])
    
    return HttpResponse()

def add_time_total_polypharmacy_events(request):
    
    return add_polypharmacy_events(request, TimeTotalPolypharmacyDispensation)

def add_time_same_class_polypharmacy_events(request):
    
    return add_polypharmacy_events(request, TimeSameClassPolypharmacyDispensation)
    
def add_time_multi_class_polypharmacy_events(request):
    
    return add_polypharmacy_events(request, TimeMultiClassPolypharmacyDispensation)

def get_time_same_class_polypharmacy_info(request):
    
    return get_table_content(request,
                             TimeSameClassPolypharmacyView,
                             possible_time_polypharmacy_variables,
                             possible_time_polypharmacy_metrics,
                             aggregate=True)

def get_time_multi_class_polypharmacy_info(request):

    return get_table_content(request,
                             TimeMultiClassPolypharmacyView,
                             possible_time_polypharmacy_variables,
                             possible_time_polypharmacy_metrics,
                             aggregate=True)

def get_time_total_polypharmacy_info(request):
    
    return get_table_content(request,
                             TimeTotalPolypharmacyView,
                             possible_time_polypharmacy_variables,
                             possible_time_polypharmacy_metrics,
                             aggregate=True)

def get_time_same_class_polypharmacy_users(request):
                       
    return get_table_content(request,
                             TimeSameClassPolypharmacyUsersView,
                             possible_time_same_class_polypharmacy_users_variables,
                             possible_time_polypharmacy_users_metrics)

def get_time_multi_class_polypharmacy_users(request):
    
    return get_table_content(request,
                             TimeMultiClassPolypharmacyUsersView,
                             possible_time_multi_class_polypharmacy_users_variables,
                             possible_time_polypharmacy_users_metrics)
    
def get_time_total_polypharmacy_users(request):
                       
    return get_table_content(request,
                             TimeTotalPolypharmacyUsersView,
                             possible_time_total_polypharmacy_users_variables,
                             possible_time_polypharmacy_users_metrics)