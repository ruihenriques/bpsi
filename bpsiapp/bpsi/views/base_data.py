from bpsi.models import Drug, MedicalSpecialty, Municipality
from django.http import JsonResponse

def get_drugs(request):
    
    drugs = {info[0]: info[1:] for info in Drug.objects.all().values_list("name", "drug_class", "drug_subclass")}
    
    return JsonResponse(drugs, safe=False)

def get_medical_specialties(request):
    
    med_specialties = {info[0]: info[1:] for info in MedicalSpecialty.objects.all().values_list("name", "spec_group", "spec_major")}
    
    return JsonResponse(med_specialties, safe=False)

def get_municipalities(request):
    
    municipalities = {tuple(info[:2]): info[2:] for info in Municipality.objects.values('name', 'district', 'nuts3__name', 'nuts3__nuts2__name', 'nuts3__nuts2__nuts1')}
    
    return JsonResponse(municipalities, safe=False)