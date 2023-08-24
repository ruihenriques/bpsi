from django.db.models import Sum
from bpsi.models import PrescriptionMetricsView
from django.http import JsonResponse

def get_prescriptions_info(request):
    """Returns a list of dictionaries containing the information about the prescriptions.
    Possible columns: [year, drug_name, drug_type, district, 
                       municipality (only when combined with district),
                       nuts3, nuts2, nuts1, age_group, gender]
    Possible group_by values: [sum_prescribed_qty, sum_dispensed_qty, 
                               sum_prescribed_ddds, sum_dispensed_ddds, sum_regular_price,
                               sum_copayment, prescription_count]"""
    columns = request.GET.getlist("columns")
    group_by = request.GET.getlist("group_by")
    filters = request.GET.getlist("filters", None)
    prescriptions = PrescriptionMetricsView.objects
    if filters is not None:
        prescriptions = prescriptions.filter(*filters)
    if columns is not None:
        prescriptions = prescriptions.values(*columns)
    prescriptions = list(prescriptions.annotate(total=Sum(*group_by)).order_by("-total"))
    return JsonResponse(prescriptions, safe=False)