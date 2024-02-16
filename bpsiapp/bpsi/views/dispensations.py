from bpsi.models import FullDispensationMetrics
from django.http import JsonResponse

def get_dispensation_statistics(request):
    return JsonResponse(FullDispensationMetrics.objects().values("user_id", "year", "week", "drug_name", "dispensed_qty"), safe=False)