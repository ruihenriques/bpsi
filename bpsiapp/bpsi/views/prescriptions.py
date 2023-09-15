from django.db.models import Sum
from bpsi.models import PrescriptionMetricsView, PrescriptionUsersByDrugTypeView, PrescriptionUsersByDrugNameView
from django.http import JsonResponse
import json

possible_prescription_variables = set(["year", "drug_name", "drug_type", "district", "municipality", "nuts3", "nuts2", "nuts1", "med_specialty", "age_group", "gender"])
possible_user_drug_type_variables = set(["year", "drug_type", "gender"])
possible_user_drug_name_variables = set(["year", "drug_name", "gender"])
possible_user_metrics = set(["user_count"])
possible_prescription_metrics = set(["population", "sum_prescribed_qty", "sum_dispensed_qty", "sum_prescribed_ddds", "sum_dispensed_ddds", "sum_regular_price", "sum_copayment", "prescription_count"])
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
        if len(data["filters"]) != len(set(data["filters"]) & possible_prescription_variables.union(possible_prescription_metrics)):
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
        if len(data["variables"]) != len(set(data["variables"]) & possible_prescription_variables):
            return JsonResponse({"error": "Invalid variables"}, status=400)
        if "municipality" in data["variables"] and "district" not in data["variables"]:
            return JsonResponse({"error": "Invalid variables. Municipality must be paired up with district!"}, status=400)
        prescriptions = prescriptions.values(*data["variables"])
    else:
        prescriptions = prescriptions.values(*possible_prescription_variables)
        
    if "metrics" not in data:
        return JsonResponse({"error": "Missing metrics"}, status=400)
    
    if len(data["metrics"]) != len(set(data["metrics"]) & possible_prescription_metrics):
        return JsonResponse({"error": "Invalid metrics"}, status=400)
    
    for metrics in data["metrics"]:
        prescriptions = prescriptions.annotate(**{metrics: Sum(metrics)})
        
    prescriptions = list(prescriptions)
    for prescription in prescriptions:
        for metric in set(data["metrics"]) & set(metrics_to_float):
            prescription[metric] = float(prescription[metric])
        
    print(prescriptions)
            
    return JsonResponse(prescriptions, safe=False)

def get_prescription_users_by_drug_type(request):
    """Returns a list of dictionaries containing the information about the users.
    Possible variables: [year, gender, drug_type]
    Possible metrics: [user_count]"""
                       
    users = PrescriptionUsersByDrugTypeView.objects.all()
    
    if not request_has_body(request):
        return JsonResponse(list(users.values()), safe=False)
    
    data = json.loads(request.body)
        
    # Ensure that the request is valid
    if "filters" in data and len(data["filters"]) != len(set(data["filters"]) 
    & possible_user_drug_type_variables.union(possible_user_metrics)):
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
        if len(data["variables"]) != len(set(data["variables"]) & possible_prescription_variables):
            return JsonResponse({"error": "Invalid variables"}, status=400)
        columns += data["variables"]
    else:
        columns += list(possible_user_drug_type_variables)
        
    if "metrics" in data:
        if len(data["metrics"]) != len(set(data["metrics"]) & possible_user_metrics):
            return JsonResponse({"error": "Invalid metrics"}, status=400)
        columns += data["metrics"]
            
    return JsonResponse(list(users.values(*columns)), safe=False)

def get_prescription_users_by_drug_name(request):
    """Returns a list of dictionaries containing the information about the users.
    Possible variables: [year, gender, drug_name]
    Possible metrics: [user_count]
    Additional possible filters: [drug_type]"""
                       
    users = PrescriptionUsersByDrugNameView.objects.all()
    
    if not request_has_body(request):
        return JsonResponse(list(users.values()), safe=False)
    
    data = json.loads(request.body)
        
    # Ensure that the request is valid
    if "filters" in data and len(data["filters"]) != len(set(data["filters"]) & 
    possible_user_drug_name_variables.union(possible_user_metrics).union(set(["drug_type"]))):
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
        if len(data["variables"]) != len(set(data["variables"]) & possible_prescription_variables):
            return JsonResponse({"error": "Invalid variables"}, status=400)
        columns += data["variables"]
    else:
        columns += list(possible_user_drug_type_variables)
        
    if "metrics" in data:
        if len(data["metrics"]) != len(set(data["metrics"]) & possible_user_metrics):
            return JsonResponse({"error": "Invalid metrics"}, status=400)
        columns += data["metrics"]
            
    return JsonResponse(list(users.values(*columns)), safe=False)