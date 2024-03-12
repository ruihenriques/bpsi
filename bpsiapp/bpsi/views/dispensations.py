from bpsi.models import BasicAggregatedDispensationsByUserView, FullAggregatedDispensationsByUserView, DrugEstimatedPeriodOfExposure, Drug
from django.http import JsonResponse, HttpResponse
from django.db.models import Q
from .utils import request_has_body
import json

def get_table_with_offset(request, table):
    
    objects = table.objects.all().order_by("user_id")
    
    if not request_has_body(request):
        return JsonResponse(list(objects.values()), safe=False)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "offset" in data:
        objects = objects[data["offset"]:]
        
    if "limit" in data:
        objects = objects[:data["limit"]]
        
    return JsonResponse(list(objects.values()), safe=False)

def get_dispensations_basic(request):
    
    return get_table_with_offset(request, BasicAggregatedDispensationsByUserView)

def get_dispensations_full(request):
    
    return get_table_with_offset(request, FullAggregatedDispensationsByUserView)

def add_estimated_periods_of_exposure(request):
    
    if not request_has_body(request):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "periods" not in data:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    period_objects = [DrugEstimatedPeriodOfExposure(box_id=info[0], quantile=info[1], period=info[2])
                      for info in data["periods"]]
    
    DrugEstimatedPeriodOfExposure.objects.bulk_create(period_objects)
    
    return HttpResponse()

def get_estimated_periods_of_exposure(request):

    if not request_has_body(request):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "quantile" not in data:
        return JsonResponse({"error": "Quantile missing from data"}, status=400)
        
    epe = DrugEstimatedPeriodOfExposure.objects.all().filter(Q(quantile=data["quantile"])).values("box_id", "period")
    
    return JsonResponse(list(epe), safe=False)