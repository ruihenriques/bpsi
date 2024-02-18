from bpsi.models import AggregatedDispensationsByUserView
from django.http import JsonResponse
from .utils import request_has_body
import json

def get_dispensations(request):
    dispensations = AggregatedDispensationsByUserView.objects.all().order_by("user_id")
    
    if not request_has_body(request):
        return JsonResponse(list(dispensations), safe=False)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if "offset" in data:
        dispensations = dispensations[data["offset"]:]
        
    if "limit" in data:
        dispensations = dispensations[:data["limit"]]
        
    return JsonResponse(list(dispensations.values()), safe=False)