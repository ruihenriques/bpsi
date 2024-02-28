from bpsi.models import TimeTotalPolypharmacyEvent, TimeSameClassPolypharmacyEvent, TimeMultiClassPolypharmacyEvent
from django.http import JsonResponse, HttpResponse
from .utils import request_has_body
import json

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
                (drug, presc_id, disp_id, med_spec, spec_group, spec_major) = disp
                events.append(TimeTotalPolypharmacyEvent(event_id=event_id, drug=drug, prescription_id=presc_id,
                                                        dispensation_id=disp_id, med_specialty=med_spec,
                                                        spec_group=spec_group, spec_major=spec_major,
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
                    (drug, presc_id, disp_id, med_spec, spec_group, spec_major) = disp
                    events.append(TimeSameClassPolypharmacyEvent(event_id=event_id, drug=drug, prescription_id=presc_id,
                                                                dispensation_id=disp_id, med_specialty=med_spec,
                                                                spec_group=spec_group, spec_major=spec_major, drug_class=drug_class,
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
                (drug_class, presc_id, disp_id, med_spec, spec_group, spec_major) = disp
                events.append(TimeMultiClassPolypharmacyEvent(event_id=event_id, drug_class=drug_class, prescription_id=presc_id,
                                                              dispensation_id=disp_id, med_specialty=med_spec,
                                                              spec_group=spec_group, spec_major=spec_major,
                                                              municipality=municipality, district=district,
                                                              nuts3=nuts3, nuts2=nuts2, nuts1=nuts1,
                                                              user_id=user_id, age_group=age_group, gender=gender))
            event_id += 1
            
    TimeMultiClassPolypharmacyEvent.objects.bulk_create(events)
    
    return HttpResponse()