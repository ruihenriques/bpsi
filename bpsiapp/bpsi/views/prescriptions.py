from django.db.models import Sum
from bpsi.models import PrescriptionMetricsView
from django.http import JsonResponse
import json

possible_columns = set(["year", "drug_name", "drug_type", "district", "municipality", "nuts3", "nuts2", "nuts1", "age_group", "gender"])
possible_metrics = set(["sum_prescribed_qty", "sum_dispensed_qty", "sum_prescribed_ddds", "sum_dispensed_ddds", "sum_regular_price", "sum_copayment", "prescription_count"])

def get_prescriptions_info(request):
    """Returns a list of dictionaries containing the information about the prescriptions.
    Possible columns: [year, drug_name, drug_type, district, 
                       municipality (only when combined with district),
                       nuts3, nuts2, nuts1, age_group, gender]
    Possible metrics: [sum_prescribed_qty, sum_dispensed_qty, 
                               sum_prescribed_ddds, sum_dispensed_ddds, sum_regular_price,
                               sum_copayment, prescription_count]"""
    data = json.loads(request.body)
    prescriptions = PrescriptionMetricsView.objects
    
    # Ensure that the request is valid
    if "filters" in data:
        pass # TODO
    if "columns" in data:
        if len(data["columns"]) != len(set(data["columns"]) & possible_columns):
            return JsonResponse({"error": "Invalid columns"}, status=400)
        prescriptions = prescriptions.values(*data["columns"])
    if "metrics" not in data:
        return JsonResponse({"error": "Missing metrics"}, status=400)
    if len(data["metrics"]) != len(set(data["metrics"]) & possible_metrics):
        return JsonResponse({"error": "Invalid metrics"}, status=400)
    for metrics in data["metrics"]:
        prescriptions = prescriptions.annotate(**{metrics: Sum(metrics)})
    prescriptions = list(prescriptions)
    return JsonResponse(prescriptions, safe=False)