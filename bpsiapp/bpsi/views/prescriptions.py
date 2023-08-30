from django.db.models import Sum
from bpsi.models import PrescriptionMetricsView
from django.http import JsonResponse
import json

possible_variables = set(["year", "drug_name", "drug_type", "district", "municipality", "nuts3", "nuts2", "nuts1", "age_group", "gender"])
possible_metrics = set(["sum_prescribed_qty", "sum_dispensed_qty", "sum_prescribed_ddds", "sum_dispensed_ddds", "sum_regular_price", "sum_copayment", "prescription_count"])
metrics_to_float = set(["sum_prescribed_ddds", "sum_dispensed_ddds", "sum_regular_price", "sum_copayment"])

def get_prescriptions_info(request):
    """Returns a list of dictionaries containing the information about the prescriptions.
    Possible variables: [year, drug_name, drug_type, district, 
                         municipality (only when combined with district),
                         nuts3, nuts2, nuts1, age_group, gender]
    Possible metrics: [sum_prescribed_qty, sum_dispensed_qty, 
                       sum_prescribed_ddds, sum_dispensed_ddds, sum_regular_price,
                       sum_copayment, prescription_count]"""
                       
    data = json.loads(request.body)
    prescriptions = PrescriptionMetricsView.objects
    
    # Ensure that the request is valid
    if "filters" in data:
        if len(data["filters"]) != len(set(data["filters"]) & possible_variables.union(possible_metrics)):
            return JsonResponse({"error": "Invalid filters"}, status=400)
        if "municipality" in data["filters"] and "district" not in data["filters"]:
            return JsonResponse({"error": "Invalid filters. Municipality must be paired up with district!"}, status=400)
        for filter in data["filters"]:
            filter_name = filter
            if not filter.endswith("__in"):
                filter_name += "__in"
            print(filter_name, data["filters"][filter])
            prescriptions = prescriptions.filter(**{filter_name: data["filters"][filter]})
            
    if "variables" in data:
        if len(data["variables"]) != len(set(data["variables"]) & possible_variables):
            return JsonResponse({"error": "Invalid variables"}, status=400)
        if "municipality" in data["variables"] and "district" not in data["variables"]:
            return JsonResponse({"error": "Invalid variables. Municipality must be paired up with district!"}, status=400)
        prescriptions = prescriptions.values(*data["variables"])
        
    if "metrics" not in data:
        return JsonResponse({"error": "Missing metrics"}, status=400)
    
    if len(data["metrics"]) != len(set(data["metrics"]) & possible_metrics):
        return JsonResponse({"error": "Invalid metrics"}, status=400)
    
    for metrics in data["metrics"]:
        prescriptions = prescriptions.annotate(**{metrics: Sum(metrics)})
        
    prescriptions = list(prescriptions)
    for prescription in prescriptions:
        for metric in set(data["metrics"]) & set(metrics_to_float):
            prescription[metric] = float(prescription[metric])
            
    return JsonResponse(prescriptions, safe=False)