from bpsi.models import PrescriptionDrug, Drug
from django.db.models import Count
from django.db import connection

def get_number_of_prescriptions_by_specialty_and_drugtype():
    with connection.cursor() as cursor:
        cursor.execute("""
                       SELECT bpsi_prescription.year, bpsi_drugsubtype.drug_type, bpsi_prescription.med_specialty, COUNT(*)
                       FROM bpsi_prescriptiondrug
                       INNER JOIN bpsi_drug ON bpsi_prescriptiondrug.drug = bpsi_drug.name
                       INNER JOIN bpsi_drugsubtype ON bpsi_drug.drug_subtype_id = bpsi_drugsubtype.name
                       INNER JOIN bpsi_prescription ON bpsi_prescriptiondrug.prescription_id = bpsi_prescription.prescription_id
                       GROUP BY bpsi_prescription.year, bpsi_drugsubtype.drug_type, bpsi_prescription.med_specialty
                       ORDER BY bpsi_prescription.year, bpsi_drugsubtype.drug_type, bpsi_prescription.med_specialty
                       """)
        results = cursor.fetchall()
    return_dict = {}
    for year, drug_type, med_specialty, count in results:
        if year not in return_dict:
            return_dict[year] = {}
        if drug_type not in return_dict[year]:
            return_dict[year][drug_type] = {}
        return_dict[year][drug_type][med_specialty] = count
    return return_dict

def get_number_of_prescribed_users_by_drugtype_and_drug():
    with connection.cursor() as cursor:
        cursor.execute("""
                       SELECT bpsi_prescription.year, bpsi_drugsubtype.drug_type, bpsi_prescriptiondrug.drug, COUNT(DISTINCT bpsi_prescription.user)
                       FROM bpsi_prescriptiondrug
                       INNER JOIN bpsi_drug ON bpsi_prescriptiondrug.drug = bpsi_drug.name
                       INNER JOIN bpsi_drugsubtype ON bpsi_drug.drug_subtype_id = bpsi_drugsubtype.name
                       INNER JOIN bpsi_prescription ON bpsi_prescriptiondrug.prescription_id = bpsi_prescription.prescription_id
                       GROUP BY bpsi_prescription.year, bpsi_drugsubtype.drug_type, bpsi_prescriptiondrug.drug
                       ORDER BY bpsi_prescription.year, bpsi_drugsubtype.drug_type, bpsi_prescriptiondrug.drug
                       """)
        results = cursor.fetchall()
    return_dict = {}
    for year, drug_type, drug, count in results:
        if year not in return_dict:
            return_dict[year] = {}
        if drug_type not in return_dict[year]:
            return_dict[year][drug_type] = {}
        return_dict[year][drug_type][drug] = count
    return return_dict

# def get_number_of_prescriptions_by_specialty_and_drugtype():
#     prescriptions = PrescriptionDrug.objects
#     prescriptions = prescriptions.select_related("prescription__med_specialty", "drug__drug_subtype")
# 
# def get_number_of_prescriptions_by_drug():
#     prescriptions = get_number_of_prescriptions(columns=("drug",), group_by=("drug",))
#     drugs = get_drugs(columns=("name", "drug_subtype__drug_type"))
#     drugs = {drug["name"]: drug["drug_subtype__drug_type"] for drug in drugs}
#     prescriptions_final = {type: [] for type in drugs.values()}
#     for prescription in prescriptions:
#         prescriptions_final[drugs[prescription["drug"]]].append(prescription)
#     print(prescriptions_final)
#     
# def get_number_of_prescriptions(filters=None, columns=None, group_by=None):
#     prescriptions = PrescriptionDrug.objects
#     if filters is not None:
#         prescriptions = prescriptions.filter(*filters)
#     if columns is not None:
#         prescriptions = prescriptions.values(*columns)
#     if group_by is not None:
#         return list(prescriptions.annotate(count=Count(*group_by)).order_by("-count"))
#     return [{"all", prescriptions.count()}]
# 
# def get_drugs(filters=None, columns=None):
#     drugs = Drug.objects
#     if filters is not None:
#         drugs = drugs.filter(*filters)
#     if columns is not None:
#         drugs = drugs.values(*columns)
#     return list(drugs)