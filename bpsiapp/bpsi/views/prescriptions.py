from django.db.models import Sum
from bpsi.models import PrescriptionMetricsView, PrescriptionUserMetricsView, PrescriptionUserMetricsGeneralView
from django.http import JsonResponse
import json

possible_variables = set(["year", "drug_name", "drug_type", "district", "municipality", "nuts3", "nuts2", "nuts1", "age_group", "gender"])
possible_overall_user_variables = set(["year", "gender"])
possible_user_variables = set(["year", "drug_type", "gender"])
possible_user_metrics = set(["user_count"])
possible_metrics = set(["sum_prescribed_qty", "sum_dispensed_qty", "sum_prescribed_ddds", "sum_dispensed_ddds", "sum_regular_price", "sum_copayment", "prescription_count"])
metrics_to_float = set(["sum_prescribed_ddds", "sum_dispensed_ddds", "sum_regular_price", "sum_copayment"])


def request_has_body(request):
    return request.body not in (None, b"{}")

def get_prescriptions_info(request):
    """Returns a list of dictionaries containing the information about the prescriptions.
    Possible variables: [year, drug_name, drug_type, district, 
                         municipality (only when combined with district),
                         nuts3, nuts2, nuts1, age_group, gender]
    Possible metrics: [sum_prescribed_qty, sum_dispensed_qty, 
                       sum_prescribed_ddds, sum_dispensed_ddds, sum_regular_price,
                       sum_copayment, prescription_count]"""
    
    prescriptions = PrescriptionMetricsView.objects.all()
    
    if not request_has_body(request):
        return JsonResponse(list(prescriptions.values()), safe=False)
    
    data = json.loads(request.body)
    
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
            if type(data["filters"][filter]) not in [list, tuple]:
                data["filters"][filter] = [data["filters"][filter]]
            prescriptions = prescriptions.filter(**{filter_name: data["filters"][filter]})
        
    if "variables" in data:
        if len(data["variables"]) != len(set(data["variables"]) & possible_variables):
            return JsonResponse({"error": "Invalid variables"}, status=400)
        if "municipality" in data["variables"] and "district" not in data["variables"]:
            return JsonResponse({"error": "Invalid variables. Municipality must be paired up with district!"}, status=400)
        prescriptions = prescriptions.values(*data["variables"])
    else:
        prescriptions = prescriptions.values(*possible_variables)
        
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
        
    print(prescriptions)
            
    return JsonResponse(prescriptions, safe=False)

def get_prescription_users_general_info(request):
    """Returns a list of dictionaries containing the information
    about the users (no distinction between drug types).
    Possible filters: [year, gender]"""
                       
    users = PrescriptionUserMetricsGeneralView.objects.all()
    
    if not request_has_body(request):
        return JsonResponse(list(users.values()), safe=False)
    
    data = json.loads(request.body)
    
    # Ensure that the request is valid
    if "filters" not in data or "year" not in data["filters"] \
    or len(data["filters"]) != len(set(data["filters"]) & possible_overall_user_variables.union(possible_user_metrics)):
        return JsonResponse({"error": "Invalid filters"}, status=400)
    
    for filter in data["filters"]:
        filter_name = filter
        if not filter.endswith("__in"):
            filter_name += "__in"
        if type(data["filters"][filter]) not in [list, tuple]:
            data["filters"][filter] = [data["filters"][filter]]
        users = users.filter(**{filter_name: data["filters"][filter]})
            
    if "variables" in data:
        if len(data["variables"]) != len(set(data["variables"]) & possible_variables):
            return JsonResponse({"error": "Invalid variables"}, status=400)
        users = users.values(*data["variables"])
    else:
        users = users.values(*possible_user_variables)
            
    return JsonResponse(list(users), safe=False)

def get_prescription_users_info(request):
    """Returns a list of dictionaries containing the information about the users.
    Possible filters: [year, gender, drug_type]"""
                       
    users = PrescriptionUserMetricsView.objects.all()
    
    if not request_has_body(request):
        return JsonResponse(list(users.values()), safe=False)
    
    data = json.loads(request.body)
        
    # Ensure that the request is valid
    if "filters" not in data or "year" not in data["filters"] \
    or len(data["filters"]) != len(set(data["filters"]) & possible_user_variables.union(possible_user_metrics)):
        return JsonResponse({"error": "Invalid filters"}, status=400)
    
    for filter in data["filters"]:
        filter_name = filter
        if not filter.endswith("__in"):
            filter_name += "__in"
        if type(data["filters"][filter]) not in [list, tuple]:
            data["filters"][filter] = [data["filters"][filter]]
        users = users.filter(**{filter_name: data["filters"][filter]})
            
    columns = []
    
    if "variables" in data:
        if len(data["variables"]) != len(set(data["variables"]) & possible_variables):
            return JsonResponse({"error": "Invalid variables"}, status=400)
        columns += data["variables"]
    else:
        columns += list(possible_user_variables)
        
    if "metrics" in data:
        if len(data["metrics"]) != len(set(data["metrics"]) & possible_user_metrics):
            return JsonResponse({"error": "Invalid metrics"}, status=400)
        columns += data["metrics"]
            
    return JsonResponse(list(users.values(*columns)), safe=False)
