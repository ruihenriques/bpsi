from bpsi.models import BasicAggregatedDispensationsByUserView, FullAggregatedDispensationsByUserView, DrugEstimatedPeriodOfExposure, Drug
from django.http import JsonResponse, HttpResponse
from django.db.models import Q
from .utils import request_has_body
import json

def get_dispensations_basic(request):
    
    dispensations = BasicAggregatedDispensationsByUserView.objects.all().order_by("user_id")
    
    if not request_has_body(request):
        return JsonResponse(list(dispensations.values()), safe=False)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "offset" in data:
        dispensations = dispensations[data["offset"]:]
        
    if "limit" in data:
        dispensations = dispensations[:data["limit"]]
        
    return JsonResponse(list(dispensations.values()), safe=False)

def get_dispensations_full(request):
    
    dispensations = FullAggregatedDispensationsByUserView.objects.all().order_by("user_id")
    
    if not request_has_body(request):
        return JsonResponse(list(dispensations.values()), safe=False)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "offset" in data:
        dispensations = dispensations[data["offset"]:]
        
    if "limit" in data:
        dispensations = dispensations[:data["limit"]]
        
    return JsonResponse(list(dispensations.values()), safe=False)

def add_estimated_periods_of_exposure(request):
    
    if not request_has_body(request):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "periods" not in data:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    drugs = {info[0]: info[1:] for info in Drug.objects.all().values_list("name", "drug_class", "drug_subclass")}
    
    period_objects = [DrugEstimatedPeriodOfExposure(drug=info[0], drug_class=drugs[info[0]][0], drug_subclass=drugs[info[0]][1], quantile=info[1], period=info[2])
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
        
    epe = DrugEstimatedPeriodOfExposure.objects.all().filter(Q(quantile=data["quantile"])).values("drug", "drug_class", "drug_subclass", "period")
    
    return JsonResponse(list(epe), safe=False)