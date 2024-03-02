from bpsi.models import TimeTotalPolypharmacyEvent, TimeSameClassPolypharmacyEvent, TimeMultiClassPolypharmacyEvent, \
    TimeSameClassPolypharmacyView, TimeMultiClassPolypharmacyView, TimeTotalPolypharmacyView, \
    TimeSameClassPolypharmacyUsersView, TimeMultiClassPolypharmacyUsersView, TimeTotalPolypharmacyUsersView
from django.http import JsonResponse, HttpResponse
from .utils import request_has_body, get_table_content
import json

possible_time_same_class_polypharmacy_variables = {"drug_class", "municipality", "district", "nuts3", "nuts2", "nuts1", "med_specialties", "spec_groups", "spec_majors", "age_group", "gender", "dispensed_drugs", "count_dispensed_drugs"}
possible_time_multi_class_polypharmacy_variables = {"municipality", "district", "nuts3", "nuts2", "nuts1", "med_specialties", "spec_groups", "spec_majors", "age_group", "gender", "dispensed_drug_classes", "dispensed_drugs", "count_dispensed_drug_classes"}
possible_time_total_polypharmacy_variables = {"municipality", "district", "nuts3", "nuts2", "nuts1", "med_specialties", "spec_groups", "spec_majors", "age_group", "gender", "dispensed_drugs", "count_dispensed_drugs"}
possible_time_polypharmacy_metrics = {"event_count"}

possible_time_same_class_polypharmacy_users_variables = {"drug_class", "max_count_dispensed_drugs"}
possible_time_multi_class_polypharmacy_users_variables = {"max_count_dispensed_drug_classes"}
possible_time_total_polypharmacy_users_variables = {"max_count_dispensed_drugs"}
possible_time_polypharmacy_users_metrics = {"user_count"}

def add_time_total_polypharmacy_events(request):
    
    if not request_has_body(request):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "data" not in data:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    events = []
    event_id = 0
    
    for user_id in data["data"]:
        for event in data["data"][user_id]:
            disps, municipality, district, nuts3, nuts2, nuts1, age_group, gender = event
            for disp in disps:
                (drug, presc_id, disp_id, med_spec, spec_groups, spec_majors) = disp
                events.append(TimeTotalPolypharmacyEvent(event_id=event_id, drug=drug, prescription_id=presc_id,
                                                        dispensation_id=disp_id, med_specialties=med_spec,
                                                        spec_groups=spec_groups, spec_majors=spec_majors,
                                                        municipality=municipality, district=district,
                                                        nuts3=nuts3, nuts2=nuts2, nuts1=nuts1,
                                                        user_id=user_id, age_group=age_group, gender=gender))
            event_id += 1
            
    TimeTotalPolypharmacyEvent.objects.bulk_create(events)
    
    return HttpResponse()

def add_time_same_class_polypharmacy_events(request):
    
    if not request_has_body(request):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "data" not in data:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    events = []
    event_id = 0
    
    for drug_class in data["data"]:
        for user_id in data["data"][drug_class]:
            for event in data["data"][drug_class][user_id]:
                disps, municipality, district, nuts3, nuts2, nuts1, age_group, gender = event
                for disp in disps:
                    (drug, presc_id, disp_id, med_spec, spec_groups, spec_majors) = disp
                    events.append(TimeSameClassPolypharmacyEvent(event_id=event_id, drug=drug, prescription_id=presc_id,
                                                                dispensation_id=disp_id, med_specialties=med_spec,
                                                                spec_groups=spec_groups, spec_majors=spec_majors, drug_class=drug_class,
                                                                municipality=municipality, district=district,
                                                                nuts3=nuts3, nuts2=nuts2, nuts1=nuts1,
                                                                user_id=user_id, age_group=age_group, gender=gender))
                event_id += 1
            
    TimeSameClassPolypharmacyEvent.objects.bulk_create(events)
    
    return HttpResponse()

def add_time_multi_class_polypharmacy_events(request):
    
    if not request_has_body(request):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "data" not in data:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    events = []
    event_id = 0
    
    for user_id in data["data"]:
        for event in data["data"][user_id]:
            disps, municipality, district, nuts3, nuts2, nuts1, age_group, gender = event
            for disp in disps:
                (drug_class, presc_id, disp_id, med_spec, spec_groups, spec_majors) = disp
                events.append(TimeMultiClassPolypharmacyEvent(event_id=event_id, drug_class=drug_class, prescription_id=presc_id,
                                                              dispensation_id=disp_id, med_specialties=med_spec,
                                                              spec_groups=spec_groups, spec_majors=spec_majors,
                                                              municipality=municipality, district=district,
                                                              nuts3=nuts3, nuts2=nuts2, nuts1=nuts1,
                                                              user_id=user_id, age_group=age_group, gender=gender))
            event_id += 1
            
    TimeMultiClassPolypharmacyEvent.objects.bulk_create(events)
    
    return HttpResponse()

def get_time_same_class_polypharmacy_info(request):
    
    return get_table_content(request,
                             TimeSameClassPolypharmacyView,
                             possible_time_same_class_polypharmacy_variables,
                             possible_time_polypharmacy_metrics,
                             aggregate=True)

def get_time_multi_class_polypharmacy_info(request):
    
    return get_table_content(request,
                             TimeMultiClassPolypharmacyView,
                             possible_time_multi_class_polypharmacy_variables,
                             possible_time_polypharmacy_metrics,
                             aggregate=True)

def get_time_total_polypharmacy_info(request):
    
    return get_table_content(request,
                             TimeTotalPolypharmacyView,
                             possible_time_total_polypharmacy_variables,
                             possible_time_polypharmacy_metrics,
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